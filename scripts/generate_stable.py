#!/usr/bin/env python3
"""
Mozart skill — generate audio with Stable Audio Open (44.1kHz stereo).
Better for isolated instruments without drums/rhythm section.

Usage:
  python3 generate_stable.py "clean bass loop 174bpm F minor" [duration_seconds] [output_path]
"""
import sys
import os
import subprocess

BOT_TOKEN_FILE = "/home/tunnel/.openclaw/openclaw.json"
VENV_PYTHON = "/home/tunnel/musicgen-env/bin/python3"
CHAT_ID = "43589178"
HF_TOKEN = os.environ.get("HF_TOKEN", "")

def get_bot_token():
    import json
    with open(BOT_TOKEN_FILE) as f:
        c = json.load(f)
    return c["channels"]["telegram"]["botToken"]

def generate(prompt: str, negative_prompt: str = "drums percussion beats low quality noise", 
             duration: float = 10.0, output_path: str = "/tmp/mozart_stable.wav"):
    code = f"""
import os
os.environ['HF_TOKEN'] = {repr(HF_TOKEN)}
from huggingface_hub import login
login(token={repr(HF_TOKEN)}, add_to_git_credential=False)
import torch, torchaudio
from diffusers import StableAudioPipeline

pipe = StableAudioPipeline.from_pretrained(
    'stabilityai/stable-audio-open-1.0',
    torch_dtype=torch.float16
).to('cuda')

audio = pipe(
    {repr(prompt)},
    negative_prompt={repr(negative_prompt)},
    num_inference_steps=200,
    audio_end_in_s={duration},
    num_waveforms_per_prompt=1,
    generator=torch.Generator('cuda').manual_seed(42),
).audios

torchaudio.save({repr(output_path)}, audio[0].cpu().float(), 44100)
print('DONE:' + {repr(output_path)})
"""
    result = subprocess.run(
        [VENV_PYTHON, "-c", code],
        capture_output=True, text=True, timeout=600
    )
    if "DONE:" not in result.stdout:
        raise RuntimeError(f"Generation failed:\n{result.stderr[-1000:]}")
    return output_path

def send_audio(file_path: str, caption: str):
    import urllib.request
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
        url, data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST"
    )
    import json
    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read())
        if not result.get("ok"):
            raise RuntimeError(f"Telegram error: {result}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: generate_stable.py <prompt> [duration=10] [negative_prompt] [output]")
        sys.exit(1)

    prompt = sys.argv[1]
    duration = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
    negative = sys.argv[3] if len(sys.argv) > 3 else "drums percussion beats low quality noise"
    output = sys.argv[4] if len(sys.argv) > 4 else "/tmp/mozart_stable.wav"

    print(f"Генерирую (Stable Audio): {prompt} ({duration}s)...")
    path = generate(prompt, negative, duration, output)
    print("Отправляю в Telegram...")
    send_audio(path, f"🎵 {prompt}")
    print("OK")
