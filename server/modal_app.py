import os
import re
import time
import shutil
import tempfile
import subprocess
from typing import List, Optional, Dict, Any

import modal
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ==============================================================================
# Modal Configuration
# ==============================================================================
APP_NAME = "jizura-forced-alignment"
app = modal.App(APP_NAME)

# Persistent volume for model weights and huggingface/torch cache
models_volume = modal.Volume.from_name("jizura-models-volume", create_if_missing=True)
CACHE_DIR = "/models"

# Container Image with system tools and Python packages
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "git")
    .pip_install(
        "torch==2.5.1",
        "torchaudio==2.5.1",
        "demucs",
        "stable-ts",
        "faster-whisper",
        "fastapi[standard]",
        "python-multipart",
        "pydantic",
    )
    .env({
        "HF_HOME": f"{CACHE_DIR}/huggingface",
        "TORCH_HOME": f"{CACHE_DIR}/torch",
    })
)

# ==============================================================================
# FastAPI Application & Swagger Setup
# ==============================================================================
web_app = FastAPI(
    title="JIZURA Forced Alignment API",
    description=(
        "Production-grade Serverless API for procedural kinetic typography.\n"
        "Separates vocals using Demucs (htdemucs) and aligns lyrics using stable-ts + Faster-Whisper large-v3."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

web_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# JIZURA Syntax Parser & AST Remapping
# ==============================================================================
def parse_jizura_syntax(raw_lyrics: str) -> List[Dict[str, Any]]:
    """
    Parses JIZURA lyrics syntax into an Abstract Syntax Tree (AST):
    - Comments: lines starting with '#'
    - Interludes: [interlude N] or [間奏 N]
    - Manual cuts: '/' inside lines
    - Emphasis: *word*
    - Hit effects: ending '!'
    - Notes/ruby: 'text|note'
    """
    ast_lines = []
    lines = raw_lyrics.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    for idx, raw_line in enumerate(lines):
        trimmed = raw_line.strip()
        if not trimmed:
            continue

        # Comment
        if trimmed.startswith("#"):
            ast_lines.append({
                "index": idx,
                "type": "comment",
                "raw_text": raw_line,
                "align_text": "",
                "words": []
            })
            continue

        # Interlude: [interlude 8] or [間奏 8]
        interlude_match = re.match(r"^\[(?:interlude|間奏)\s*(\d+)?\]", trimmed, re.IGNORECASE)
        if interlude_match:
            duration = float(interlude_match.group(1)) if interlude_match.group(1) else 4.0
            ast_lines.append({
                "index": idx,
                "type": "interlude",
                "duration": duration,
                "raw_text": raw_line,
                "align_text": "",
                "words": []
            })
            continue

        # Spoken lyrics line
        # Extract manual cuts: '/'
        # Extract emphasis: '*word*'
        # Extract annotations: '|note'
        clean_words = []
        cuts = []
        emphasis = []

        # Split into parts by manual cut '/'
        cut_segments = trimmed.split("/")
        word_counter = 0

        for seg_idx, segment in enumerate(cut_segments):
            # Remove ruby annotation |note for alignment (e.g. 'lyric|note' -> 'lyric')
            clean_segment = re.sub(r"\|[^\s]+", "", segment)
            
            # Find words in this segment
            # A word may be surrounded by * like *trong suốt* or *word*
            raw_tokens = clean_segment.split()
            for token in raw_tokens:
                # Check emphasis
                is_emphasized = False
                clean_token = token
                if clean_token.startswith("*") and clean_token.endswith("*") and len(clean_token) > 2:
                    is_emphasized = True
                    clean_token = clean_token[1:-1]
                elif "*" in clean_token:
                    is_emphasized = True
                    clean_token = clean_token.replace("*", "")

                # Strip punctuation for cleaner alignment if needed, but keep letters/numbers
                clean_token_text = re.sub(r"[!?,.:;\"'()]+$", "", clean_token)
                clean_token_text = re.sub(r"^[!?,.:;\"'()]+", "", clean_token_text)

                if clean_token_text:
                    if is_emphasized:
                        emphasis.append({
                            "start_word": word_counter,
                            "end_word": word_counter
                        })
                    clean_words.append(clean_token_text)
                    word_counter += 1

            if seg_idx < len(cut_segments) - 1:
                # There is a manual cut after the current word count
                cuts.append({
                    "after_word": word_counter - 1,
                    "time": None  # to be filled after alignment
                })

        align_line_text = " ".join(clean_words)
        ast_lines.append({
            "index": idx,
            "type": "lyrics",
            "raw_text": raw_line,
            "align_text": align_line_text,
            "cuts": cuts,
            "emphasis": emphasis,
            "expected_words": clean_words,
            "words": []
        })

    return ast_lines


def format_lrc_timestamp(seconds: float) -> str:
    """Formats seconds into [mm:ss.xx] standard LRC timestamp."""
    if seconds < 0:
        seconds = 0.0
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"[{minutes:02d}:{secs:05.2f}]"


# ==============================================================================
# Modal Service Class (Resident GPU Models)
# ==============================================================================
@app.cls(
    image=image,
    gpu="T4",
    volumes={"/models": models_volume},
    timeout=600,
    scaledown_window=60,
)
class AlignerService:
    @modal.enter()
    def load_models(self):
        import torch
        import demucs.pretrained
        import stable_whisper

        print("=== [Modal GPU] Initializing Models on NVIDIA T4 ===")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # 1. Demucs model
        print("Loading Demucs model (htdemucs)...")
        self.separator = demucs.pretrained.get_model("htdemucs")
        self.separator.to(self.device)
        print("Demucs model ready.")

        # 2. Faster-Whisper via stable-ts
        print("Loading Faster-Whisper (large-v3) via stable-ts...")
        self.whisper_model = stable_whisper.load_faster_whisper(
            "large-v3",
            device=self.device,
            compute_type="float16" if self.device == "cuda" else "float32",
            download_root=f"{CACHE_DIR}/huggingface",
        )
        print("Faster-Whisper model ready.")
        models_volume.commit()

    def separate_vocals(self, audio_path: str, output_dir: str) -> str:
        """Runs Demucs to separate vocals and returns the path to vocals.wav."""
        print(f"Running Demucs separation on: {audio_path}")
        cmd = [
            "demucs",
            "--two-stems=vocals",
            "-n", "htdemucs",
            "-o", output_dir,
            audio_path,
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode != 0:
            print("Demucs stderr:", result.stderr)
            raise RuntimeError(f"Demucs separation failed: {result.stderr[-500:]}")

        base_name = os.path.splitext(os.path.basename(audio_path))[0]
        vocals_path = os.path.join(output_dir, "htdemucs", base_name, "vocals.wav")

        if not os.path.exists(vocals_path):
            # Fallback search if base_name was normalized
            for root, _, files in os.walk(output_dir):
                if "vocals.wav" in files:
                    vocals_path = os.path.join(root, "vocals.wav")
                    break

        if not os.path.exists(vocals_path):
            raise FileNotFoundError(f"Could not locate separated vocals.wav in {output_dir}")

        print(f"Vocals successfully separated: {vocals_path}")
        return vocals_path

    @modal.method()
    def align_audio(
        self,
        audio_bytes: bytes,
        filename: str,
        raw_lyrics: str,
        language: str = "vi",
    ) -> Dict[str, Any]:
        start_time = time.time()

        # Step 1: Parse JIZURA Syntax into AST
        ast_lines = parse_jizura_syntax(raw_lyrics)
        spoken_lines = [l for l in ast_lines if l["type"] == "lyrics" and l["align_text"]]

        if not spoken_lines:
            raise HTTPException(status_code=400, detail="Không tìm thấy câu hát hợp lệ nào trong văn bản lời.")

        # Full spoken text for alignment
        align_text = "\n".join(l["align_text"] for l in spoken_lines)

        with tempfile.TemporaryDirectory() as temp_dir:
            input_ext = os.path.splitext(filename)[1] or ".mp3"
            input_audio_path = os.path.join(temp_dir, f"input{input_ext}")
            with open(input_audio_path, "wb") as f:
                f.write(audio_bytes)

            # Step 2: Separate vocals using Demucs
            demucs_out_dir = os.path.join(temp_dir, "demucs_out")
            os.makedirs(demucs_out_dir, exist_ok=True)
            vocals_path = self.separate_vocals(input_audio_path, demucs_out_dir)

            # Step 3: Run Forced Alignment with stable-ts + Faster-Whisper
            print("Running stable-ts Forced Alignment with VAD + nonspeech_skip...")
            try:
                alignment_result = self.whisper_model.align(
                    vocals_path,
                    align_text,
                    language=language or "vi",
                    vad=True,
                    vad_threshold=0.20,
                    suppress_silence=True,
                    suppress_word_ts=True,
                    nonspeech_skip=5.0,
                    verbose=False,
                )
            except Exception as e:
                print(f"Primary alignment with vad=True failed: {e}. Running fallback pass...")
                # Fallback pass without aggressive VAD
                alignment_result = self.whisper_model.align(
                    vocals_path,
                    align_text,
                    language=language or "vi",
                    vad=False,
                    suppress_silence=True,
                    verbose=False,
                )

            # Extract word timestamps from alignment_result
            flat_words = []
            for seg in alignment_result.segments:
                for w in seg.words:
                    clean_w = w.word.strip()
                    if clean_w:
                        flat_words.append({
                            "text": clean_w,
                            "start": round(w.start, 2),
                            "end": round(w.end, 2),
                            "probability": round(float(getattr(w, "probability", 0.95)), 2),
                        })

            # Step 4: Map timestamps back to AST lines & tokens
            word_idx = 0
            final_lines = []
            lrc_lines = []

            for line in ast_lines:
                if line["type"] != "lyrics":
                    # Non-lyric line (interlude, comment)
                    if line["type"] == "interlude":
                        lrc_lines.append(line["raw_text"])
                    continue

                line_words = []
                num_expected = len(line["expected_words"])

                for _ in range(num_expected):
                    if word_idx < len(flat_words):
                        w_info = flat_words[word_idx]
                        line_words.append({
                            "index": len(line_words),
                            "text": w_info["text"],
                            "start": w_info["start"],
                            "end": w_info["end"],
                            "probability": w_info["probability"],
                        })
                        word_idx += 1

                line_start = line_words[0]["start"] if line_words else 0.0
                line_end = line_words[-1]["end"] if line_words else line_start + 2.0

                # Calculate manual cut times
                for cut in line.get("cuts", []):
                    after_w = cut["after_word"]
                    next_w_idx = after_w + 1
                    if 0 <= next_w_idx < len(line_words):
                        cut["time"] = line_words[next_w_idx]["start"]
                    else:
                        cut["time"] = line_end

                line_output = {
                    "index": line["index"],
                    "source_line": line["index"],
                    "raw_text": line["raw_text"],
                    "align_text": line["align_text"],
                    "start": line_start,
                    "end": line_end,
                    "cuts": line.get("cuts", []),
                    "emphasis": line.get("emphasis", []),
                    "words": line_words,
                }
                final_lines.append(line_output)

                # Format LRC preserving raw_text (including / and * for JIZURA)
                timestamp_str = format_lrc_timestamp(line_start)
                lrc_lines.append(f"{timestamp_str}{line['raw_text']}")

            total_duration = flat_words[-1]["end"] if flat_words else 0.0
            processing_time_ms = int((time.time() - start_time) * 1000)

            return {
                "api_version": "1",
                "success": True,
                "audio_duration": total_duration,
                "processing_ms": processing_time_ms,
                "language": language,
                "model": {
                    "alignment": "faster-whisper-large-v3",
                    "separator": "htdemucs",
                },
                "lrc": "\n".join(lrc_lines),
                "lines": final_lines,
                "warnings": [],
            }


# ==============================================================================
# ASGI App Handler for Modal
# ==============================================================================
@web_app.get("/", summary="Health Check")
async def health_check():
    return {
        "status": "healthy",
        "service": "JIZURA Forced Alignment API",
        "gpu": "NVIDIA T4",
        "version": "1.0.0",
        "docs": "/docs",
    }


@web_app.post("/align", summary="Forced Alignment for JIZURA")
async def align_endpoint(
    audio: UploadFile = File(..., description="File âm thanh (MP3, WAV, M4A, FLAC)"),
    lyrics: str = Form(..., description="Văn bản lời bài hát (hỗ trợ cú pháp JIZURA '/', '*', '!')"),
    language: str = Form("vi", description="Mã ngôn ngữ (mặc định 'vi')"),
):
    if not audio.filename:
        raise HTTPException(status_code=400, detail="Thiếu file âm thanh.")

    if not lyrics.strip():
        raise HTTPException(status_code=400, detail="Lời bài hát không được để trống.")

    audio_bytes = await audio.read()
    if len(audio_bytes) < 1024:
        raise HTTPException(status_code=400, detail="File âm thanh quá nhỏ hoặc rỗng.")

    service = AlignerService()
    try:
        result = service.align_audio.remote(
            audio_bytes=audio_bytes,
            filename=audio.filename,
            raw_lyrics=lyrics,
            language=language,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý alignment: {str(e)}")


@app.function(
    image=image,
    timeout=600,
)
@modal.asgi_app()
def fastapi_app():
    return web_app
