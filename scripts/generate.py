#!/usr/bin/env python3
"""
Mozart skill — generate audio sample with MusicGen Large and send via Telegram.

Usage:
  python3 generate.py "dark 808 bass loop 140bpm trap" [duration_seconds] [output_path]

Args:
  prompt          - Text description of the sample
  duration        - Duration in seconds (default: 10, max: 30)
  output_path     - Output .wav path (default: /tmp/mozart_sample.wav)
"""
import sys
import os
import subprocess

BOT_TOKEN_FILE = "/home/tunnel/.openclaw/openclaw.json"
VENV_PYTHON = "/home/tunnel/musicgen-env/bin/python3"
CHAT_ID = "43589178"

def get_bot_token():
    import json
    with open(BOT_TOKEN_FILE) as f:
        c = json.load(f)
    return c["channels"]["telegram"]["botToken"]

def generate(prompt: str, duration: int = 10, output_path: str = "/tmp/mozart_sample.wav"):
    max_new_tokens = int(duration * 50)  # ~50 tokens per second for MusicGen

    code = f"""
import torch, scipy
from transformers import MusicgenForConditionalGeneration, AutoProcessor
processor = AutoProcessor.from_pretrained("facebook/musicgen-large")
model = MusicgenForConditionalGeneration.from_pretrained(
    "facebook/musicgen-large", torch_dtype=torch.float16
).to("cuda")
inputs = processor(text=[{repr(prompt)}], padding=True, return_tensors="pt").to("cuda")
audio = model.generate(**inputs, max_new_tokens={max_new_tokens})
sr = model.config.audio_encoder.sampling_rate
scipy.io.wavfile.write({repr(output_path)}, sr, audio[0][0].cpu().float().numpy())
print("DONE:" + {repr(output_path)})
"""
    result = subprocess.run(
        [VENV_PYTHON, "-c", code],
        capture_output=True, text=True, timeout=600
    )
    if "DONE:" not in result.stdout:
        raise RuntimeError(f"Generation failed:\n{result.stderr[-1000:]}")
    return output_path

def send_audio(file_path: str, caption: str):
    import urllib.request, urllib.parse
    token = get_bot_token()
    url = f"https://api.telegram.org/bot{token}/sendAudio"

    with open(file_path, "rb") as f:
        data = f.read()

    boundary = "----MozartBoundary"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{CHAT_ID}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="audio"; filename="sample.wav"\r\n'
        f"Content-Type: audio/wav\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()

    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        import json
        result = json.loads(resp.read())
        if not result.get("ok"):
            raise RuntimeError(f"Telegram error: {result}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: generate.py <prompt> [duration=10] [output=/tmp/mozart_sample.wav]")
        sys.exit(1)

    prompt = sys.argv[1]
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    output = sys.argv[3] if len(sys.argv) > 3 else "/tmp/mozart_sample.wav"

    print(f"Генерирую: {prompt} ({duration}s)...")
    path = generate(prompt, duration, output)
    print(f"Отправляю в Telegram...")
    send_audio(path, f"🎵 {prompt}")
    print("OK")
