"""Prototype « dessin animé » : illustrations (Gemini image, Vertex AI) et voix (Chirp 3 HD) d'un cartoon.json.

1. Planche de personnages (une fois) : tous les personnages de face, fond uni ; sert de référence.
2. Chaque scène est générée avec la planche en image de référence, pour garder les mêmes personnages.
3. Une ligne de narration = un fichier de voix ; narration.wav + timeline.json (début/fin de chaque ligne).

Usage : python3 pipeline/cartoon_assets.py videos/proto-cartoon [scene_id ...]
Une image déjà présente n'est pas refaite (la supprimer pour la refaire). Coût : quelques centimes par image.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from synthesize import synthesize  # noqa: E402

V = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
cfg = json.loads((V / "cartoon.json").read_text())
TOKEN = os.environ["GOOGLE_ACCESS_TOKEN"]
PROJECT = os.environ.get("GOOGLE_PROJECT", "business-ytb")
MODELS = [m for m in os.environ.get("IMAGE_MODELS", "").split(",") if m] or [
    "gemini-3-pro-image", "gemini-3-pro-image-preview", "gemini-3.1-flash-image", "gemini-3-flash-image",
    "gemini-2.5-flash-image"]
MISSING = set()  # modèles absents (404) : on ne les redemande pas
IMG = V / "illus"
IMG.mkdir(parents=True, exist_ok=True)


def generate(prompt, refs=(), aspect="16:9"):
    parts = [{"inlineData": {"mimeType": "image/png", "data": base64.b64encode(r.read_bytes()).decode()}} for r in refs]
    parts.append({"text": prompt})
    last = None
    for model in MODELS:
        if model in MISSING:
            continue
        for image_config in ({"aspectRatio": aspect, "imageSize": "2K"}, {"aspectRatio": aspect}):
            body = {"contents": [{"role": "user", "parts": parts}],
                    "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": image_config}}
            url = (f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/"
                   f"{model}:generateContent")
            data = None
            for attempt in range(6):
                req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                             headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=300) as r:
                        data = json.load(r)
                    break
                except urllib.error.HTTPError as e:
                    last = f"{model} {image_config}: {e.code} {e.read().decode()[:200]}"
                    print("  ", last.splitlines()[0])
                    if e.code == 429:
                        time.sleep(40 + 20 * attempt)  # quota par minute : on attend
                        continue
                    if e.code == 404:
                        MISSING.add(model)
                    break
            if model in MISSING:
                break
            if data is None:
                continue
            for p in data["candidates"][0]["content"].get("parts", []):
                if "inlineData" in p:
                    return base64.b64decode(p["inlineData"]["data"]), model
            last = f"{model}: pas d'image dans la réponse"
            print("  ", last)
    raise RuntimeError(last)


style, chars = cfg["style"], cfg["characters"]
sheet = IMG / "personnages.png"
if not sheet.exists():
    png, model = generate(style + " Character reference sheet: the four recurring characters of the series standing side by "
                          "side, full body, front view, neutral friendly pose, plain cream background. " + " ".join(chars.values()))
    sheet.write_bytes(png)
    print("planche", model)

log = {}
for s in cfg["scenes"]:
    out = IMG / f"{s['id']}.png"
    if out.exists() and (not ONLY or s["id"] not in ONLY):
        continue
    who = " ".join(v for k, v in chars.items() if k in s["prompt"].lower() or k.upper() in s["prompt"])
    prompt = (f"{style} Use exactly the same character designs as in the reference sheet (same faces, hair, clothes, "
              f"colors). Characters: {who} Scene: {s['prompt']}")
    png, model = generate(prompt, refs=[sheet])
    out.write_bytes(png)
    log[s["id"]] = model
    print(s["id"], model)

# Voix
voice = json.loads(Path("config/voice.json").read_text())
rate = voice["sample_rate_hertz"]
pcm, timeline, cursor = bytearray(), [], 0.3
pcm += bytes(int(0.3 * rate) * 2)
for i, line in enumerate(cfg["lines"]):
    audio = synthesize(line["text"], voice, TOKEN)
    dur = len(audio) / 2 / rate
    timeline.append({"i": i, "start": round(cursor, 3), "end": round(cursor + dur, 3)})
    pcm += audio
    cursor += dur
    pause = line.get("pause_after", 0.35)
    pcm += bytes(int(pause * rate) * 2)
    cursor += int(pause * rate) / rate
pcm += bytes(int(1.5 * rate) * 2)
with wave.open(str(V / "narration.wav"), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(rate)
    w.writeframes(bytes(pcm))
(V / "timeline.json").write_text(json.dumps({"duration": round(len(pcm) / 2 / rate, 3), "lines": timeline}, indent=1) + "\n")
print("voix", round(len(pcm) / 2 / rate, 1), "s")
