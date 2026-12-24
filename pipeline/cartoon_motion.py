"""Faire vraiment bouger les personnages du dessin animé (image -> vidéo, Veo sur Vertex AI).

Demande d'aurelien (22/12/2026) : vérifier si, dans les vidéos à millions de vues, les personnages bougent ; chez
Economics Decoded (1,9 M) ils font des gestes simples (servir un verre, verser, traverser la scène). Nos images
fixes zoomées ne suffisent pas : chaque illustration listée dans videos/<v>/motion.json devient un plan animé de
quelques secondes, à partir de l'illustration elle-même (mêmes personnages, même style).

motion.json : {"seconds": 4, "clips": [{"id": "counter", "prompt": "the manager slides the popcorn across the counter"}]}
Sortie : videos/<v>/anim/<id>.mp4 (muet ; le son reste celui du montage). Un clip déjà présent n'est pas refait.
Usage : python3 pipeline/cartoon_motion.py videos/<v> [id ...]
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

V = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
cfg = json.loads((V / "motion.json").read_text())
PROJECT = os.environ.get("GOOGLE_PROJECT", "business-ytb")
LOC = os.environ.get("VEO_LOCATION", "us-central1")
MODELS = [m for m in os.environ.get("VEO_MODELS", "").split(",") if m] or cfg.get("models") or [
    "veo-3.1-lite-generate-001", "veo-3.1-lite-generate-preview", "veo-3.1-fast-generate-001",
    "veo-3.1-fast-generate-preview", "veo-3.0-fast-generate-001", "veo-2.0-generate-001"]
MISSING = set()
# t = 0 : premier appel = jeton neuf demandé à gcloud. Le jeton du workflow a l'âge du job, pas du script : après
# 1 h 30 d'illustrations (vidéo 17 v3, 24/12/2026), il était périmé et tous les clips ont échoué en 401.
_TOK = {"v": os.environ["GOOGLE_ACCESS_TOKEN"], "t": 0.0}
STYLE = ("Keep the exact same flat 2D cartoon style, colors, outlines and character designs as the input image. "
         "Simple, clear, readable cartoon animation: the characters move naturally (gestures, small steps, facial "
         "expression, blinking). Static camera, no zoom, no cut. No text, no letters, no logos, no new characters. ")


def token():
    if time.time() - _TOK["t"] > 2400:
        try:
            _TOK["v"] = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True,
                                       check=True).stdout.strip()
            _TOK["t"] = time.time()
        except (OSError, subprocess.CalledProcessError) as e:
            print("   jeton non renouvelé :", e)
    return _TOK["v"]


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def animate(image, prompt, seconds):
    last = None
    for model in MODELS:
        if model in MISSING:
            continue
        base = f"https://{LOC}-aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/{LOC}/publishers/google/models/{model}"
        params = {"aspectRatio": "16:9", "sampleCount": 1, "durationSeconds": seconds, "resolution": "1080p",
                  "generateAudio": False, "personGeneration": "allow_adult"}
        body = {"instances": [{"prompt": STYLE + prompt,
                               "image": {"bytesBase64Encoded": base64.b64encode(image.read_bytes()).decode(),
                                         "mimeType": "image/png"}}], "parameters": params}
        for attempt in range(5):
            try:
                op = post(base + ":predictLongRunning", body)
                break
            except urllib.error.HTTPError as e:
                msg = e.read().decode()[:300]
                last = f"{model}: {e.code} {msg}"
                print("  ", last)
                if e.code == 400 and ("resolution" in msg or "generateAudio" in msg or "duration" in msg):
                    params.pop("resolution", None)
                    params.pop("generateAudio", None)
                    if "duration" in msg:
                        params["durationSeconds"] = 5 if model.startswith("veo-2") else 4
                    continue
                if e.code == 429:
                    time.sleep(60 + 30 * attempt)
                    continue
                if e.code in (404, 403, 400):
                    MISSING.add(model)
                break
        else:
            continue
        if model in MISSING or "name" not in locals().get("op", {}):
            continue
        name = op["name"]
        for _ in range(90):
            time.sleep(10)
            r = post(base + ":fetchPredictOperation", {"operationName": name})
            if r.get("done"):
                if "error" in r:
                    last = f"{model}: {r['error']}"
                    print("  ", last)
                    break
                resp = r.get("response", {})
                vids = resp.get("videos") or []
                if vids and vids[0].get("bytesBase64Encoded"):
                    return base64.b64decode(vids[0]["bytesBase64Encoded"]), model, params.get("durationSeconds")
                last = f"{model}: pas de vidéo ({str(resp)[:200]})"
                print("  ", last)
                break
        op = {}
    raise RuntimeError(last)


out_dir = V / "anim"
out_dir.mkdir(exist_ok=True)
log_path = out_dir / "log.json"
log = json.loads(log_path.read_text()) if log_path.exists() else {}
failed = []
for c in cfg["clips"]:
    out = out_dir / f"{c['id']}.mp4"
    if out.exists() and (not ONLY or c["id"] not in ONLY):
        continue
    if ONLY and c["id"] not in ONLY and out.exists():
        continue
    img = V / "illus" / f"{c.get('image', c['id'])}.png"
    try:
        data, model, secs = animate(img, c["prompt"], c.get("seconds", cfg.get("seconds", 4)))
    except Exception as e:  # noqa: BLE001
        print("ÉCHEC", c["id"], e)
        failed.append(c["id"])
        continue
    out.write_bytes(data)
    log[c["id"]] = {"model": model, "seconds": secs, "prompt": c["prompt"]}
    log_path.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n")
    print(c["id"], model, secs, "s", flush=True)
if failed:
    sys.exit(f"clips manquants : {' '.join(failed)}")
