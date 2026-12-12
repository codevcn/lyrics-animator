import io, math, struct, sys, time, urllib.request, json, ssl
sys.stdout.reconfigure(encoding='utf-8')

def generate_sine_wave(duration_sec=10.0, freq=440.0, sample_rate=16000):
    num_samples = int(duration_sec * sample_rate)
    wav_io = io.BytesIO()
    wav_io.write(b"RIFF")
    wav_io.write(struct.pack("<I", 36 + num_samples * 2))
    wav_io.write(b"WAVEfmt ")
    wav_io.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
    wav_io.write(b"data")
    wav_io.write(struct.pack("<I", num_samples * 2))
    for i in range(num_samples):
        val = int(32767.0 * 0.5 * math.sin(2.0 * math.pi * freq * i / sample_rate))
        wav_io.write(struct.pack("<h", val))
    return wav_io.getvalue()

def test_full_features():
    url = "https://codevoicainay--jizura-forced-alignment-fastapi-app.us-east.modal.run/align"
    audio_data = generate_sine_wave(duration_sec=10.0)
    lyrics = (
        "# Dòng bình luận đầu bài hát\n"
        "[interlude 4]\n"
        "Một chiều mưa rơi/ trôi đi bao ký ức\n"
        "[interlude 2]\n"
        "Tìm lại *giấc mơ* xưa!"
    )
    boundary = "----WebKitFormBoundaryComplexTest"
    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(b'Content-Disposition: form-data; name="audio"; filename="complex_test.wav"\r\n')
    body.extend(b"Content-Type: audio/wav\r\n\r\n")
    body.extend(audio_data)
    body.extend(b"\r\n")
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(b'Content-Disposition: form-data; name="lyrics"\r\n\r\n')
    body.extend(lyrics.encode("utf-8"))
    body.extend(b"\r\n")
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(b'Content-Disposition: form-data; name="language"\r\n\r\n')
    body.extend(b"vi\r\n")
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))

    req = urllib.request.Request(url, data=bytes(body), method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    ctx = ssl._create_unverified_context()

    start_t = time.time()
    with urllib.request.urlopen(req, context=ctx, timeout=300) as resp:
        elapsed = time.time() - start_t
        data = json.loads(resp.read().decode("utf-8"))
        print(f"Status: {resp.status} in {elapsed:.2f}s")
        print("API Response success:", data.get("success"))
        print("LRC Output:")
        print(data.get("lrc"))
        print("\nLines details:")
        for l in data.get("lines", []):
            print(f"- Line idx={l.get('index')} src_line={l.get('source_line')}: raw='{l.get('raw_text')}' start={l.get('start')} cuts={l.get('cuts')} emph={l.get('emphasis')}")

if __name__ == "__main__":
    test_full_features()
