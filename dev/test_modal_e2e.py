import io, math, struct, sys, time, urllib.request, json
sys.stdout.reconfigure(encoding='utf-8')

def generate_sine_wave(duration_sec=3.0, freq=440.0, sample_rate=16000):
    num_samples = int(duration_sec * sample_rate)
    wav_io = io.BytesIO()
    
    # Write WAV header
    wav_io.write(b"RIFF")
    wav_io.write(struct.pack("<I", 36 + num_samples * 2))
    wav_io.write(b"WAVEfmt ")
    wav_io.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
    wav_io.write(b"data")
    wav_io.write(struct.pack("<I", num_samples * 2))
    
    # Write sine wave samples
    for i in range(num_samples):
        val = int(32767.0 * 0.5 * math.sin(2.0 * math.pi * freq * i / sample_rate))
        wav_io.write(struct.pack("<h", val))
        
    return wav_io.getvalue()

def test_api():
    url = "https://codevoicainay--jizura-forced-alignment-fastapi-app.us-east.modal.run/align"
    print(f"Connecting to Modal API: {url}...")
    
    audio_data = generate_sine_wave(duration_sec=3.0)
    lyrics = "Một chiều mưa rơi/ trôi đi bao ký ức\nTìm lại *giấc mơ* xưa!"
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    
    body = bytearray()
    
    # Audio field
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(b'Content-Disposition: form-data; name="audio"; filename="test.wav"\r\n')
    body.extend(b"Content-Type: audio/wav\r\n\r\n")
    body.extend(audio_data)
    body.extend(b"\r\n")
    
    # Lyrics field
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(b'Content-Disposition: form-data; name="lyrics"\r\n\r\n')
    body.extend(lyrics.encode("utf-8"))
    body.extend(b"\r\n")
    
    # Language field
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(b'Content-Disposition: form-data; name="language"\r\n\r\n')
    body.extend(b"vi\r\n")
    
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))
    
    req = urllib.request.Request(url, data=bytes(body), method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    
    import ssl
    ctx = ssl._create_unverified_context()
    
    start_t = time.time()
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=300) as resp:
            elapsed = time.time() - start_t
            status = resp.status
            content = resp.read().decode("utf-8")
            data = json.loads(content)
            print(f"Status: {status} in {elapsed:.2f}s")
            print("API Response success:", data.get("success"))
            print("Audio duration:", data.get("audio_duration"))
            print("Processing time ms:", data.get("processing_ms"))
            print("Total lines:", len(data.get("lines", [])))
            for line in data.get("lines", []):
                print(f"Line {line.get('index')}: [{line.get('start')} -> {line.get('end')}] cuts={line.get('cuts')}")
            print("\nLRC Output:")
            print(data.get("lrc"))
            return True
    except Exception as e:
        print(f"Error calling Modal API: {e}")
        return False

if __name__ == "__main__":
    test_api()
