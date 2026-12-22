"""Format « dessin animé » : illustrations (Gemini image, Vertex AI) et voix (Chirp 3 HD) d'un cartoon.json.

1. Planche de personnages (une fois) : tous les personnages de face, fond uni ; sert de référence.
2. Chaque scène est générée avec la planche en image de référence, pour garder les mêmes personnages.
3. Une ligne de narration = un fichier de voix ; narration.wav + timeline.json (début/fin de chaque ligne).

Usage : python3 pipeline/cartoon_assets.py videos/<v> [scene_id ...]
Vidéo longue (format dessin animé, depuis le 22/12/2026) : videos/<v>/cartoon.json = {"characters": {extras}, "scenes":
[{"id", "prompt"}], "thumbnail": {"prompt"}} ; la voix vient alors de la chaîne habituelle (script.md, produce-video.yml).
Seul le prototype (videos/proto-cartoon, champ "lines") fait aussi sa voix ici.
Une image déjà présente n'est pas refaite (la supprimer pour la refaire). Coût : quelques centimes par image.
"""
import base64
import json
import os
import re
import subprocess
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
_TOK = {"v": TOKEN, "t": time.time()}


def token():
    """Jeton Google : celui du workflow vit 1 h ; au-delà de 40 min, on en redemande un à gcloud (fédération GitHub)."""
    if time.time() - _TOK["t"] > 2400:
        try:
            _TOK["v"] = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True,
                                       check=True).stdout.strip()
            _TOK["t"] = time.time()
            print("   jeton renouvelé")
        except (OSError, subprocess.CalledProcessError) as e:
            print("   jeton non renouvelé :", e)
    return _TOK["v"]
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
                                             headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"})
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


# Distribution récurrente de la chaîne (config/cartoon.json) + personnages propres à la vidéo (cartoon.json "characters").
CHAN = json.loads(Path("config/cartoon.json").read_text())
style = cfg.get("style") or CHAN["style"]
cast = CHAN["cast"]
extras = {k: v for k, v in cfg.get("characters", {}).items() if k not in cast}
chars = {**cast, **cfg.get("characters", {})}
refs = []
chan_sheet = Path(CHAN["sheet"])
if not chan_sheet.exists():
    chan_sheet.parent.mkdir(parents=True, exist_ok=True)
    seed = [Path(p) for p in CHAN.get("seed_refs", []) if Path(p).exists()]
    png, model = generate(style + " Character reference sheet of the channel's recurring characters, side by side, full body, "
                          "front view, neutral friendly pose, plain cream background, nobody else. " + " ".join(cast.values())
                          + (" Keep exactly the same faces, hair and clothes as in the reference image." if seed else ""), refs=seed)
    chan_sheet.write_bytes(png)
    print("planche de la chaîne", model)
refs.append(chan_sheet)
sheet = IMG / "personnages.png"
if extras and not sheet.exists():
    png, model = generate(style + " Character reference sheet: these characters side by side, full body, front view, neutral "
                          "pose, plain cream background, nobody else. " + " ".join(extras.values()))
    sheet.write_bytes(png)
    print("planche de la vidéo", model)
if sheet.exists():
    refs.append(sheet)

scenes = list(cfg["scenes"])
if cfg.get("thumbnail"):
    scenes.append({"id": "thumb", "prompt": "YouTube thumbnail composition: one bold, simple, instantly readable action, "
                   "exaggerated facial expressions, strong contrast, close framing, the top quarter of the image kept simple "
                   "(plain background) for a title added later. " + cfg["thumbnail"]["prompt"]})
failed = []
for s in scenes:
    out = IMG / f"{s['id']}.png"
    if out.exists() and (not ONLY or s["id"] not in ONLY):
        continue
    who = " ".join(v for k, v in chars.items() if re.search(rf"\b{re.escape(k)}\b", s["prompt"], re.I))
    prompt = (f"{style} The reference images are character model sheets: use them ONLY for how the characters look "
              f"(same faces, hair, clothes, colors). Do NOT copy their layout: no line-up of characters standing side by "
              f"side, no plain sheet background, no border or frame around the picture. Draw only the characters named "
              f"in the scene, each one exactly once, acting in a real setting. Characters: "
              f"{who or 'none of the reference characters unless described'} Scene: {s['prompt']}")
    try:
        png, model = generate(prompt, refs=refs, aspect=s.get("aspect", cfg.get("aspect", "16:9")))
    except Exception as e:  # noqa: BLE001 - on continue : les images faites sont commitées, on relance pour le reste
        print("ÉCHEC", s["id"], e)
        failed.append(s["id"])
        continue
    out.write_bytes(png)
    print(s["id"], model, flush=True)

if "lines" not in cfg:
    if failed:
        sys.exit(f"images manquantes : {' '.join(failed)}")
    sys.exit(0)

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
