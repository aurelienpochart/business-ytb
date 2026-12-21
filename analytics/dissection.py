"""Dissection des vidéos qui cartonnent : comment elles sont écrites et montées (lecture seule).

Demande d'aurelien (21/12/2026) : regarder comment elles sont faites, comment les phrases sont tournées,
par quoi elles commencent, sur quel ton, avec quel langage, « absolument tout ».

Prend les meilleures vidéos de analytics/veille.json (outliers des chaînes de référence, plus vues du mois,
Shorts) et, pour chacune :
- sous-titres (manuels sinon automatiques) via yt-dlp : débit (mots/min), longueur des phrases, « you » vs
  « I/we », questions, chiffres par minute, mots d'émotion, et des extraits courts (les 30 premières secondes,
  une phrase à chaque dixième de la vidéo pour voir la structure et les transitions, la fin) ;
- les 60 premières secondes en basse définition : nombre de plans (détection de changement de scène) et
  8 images (0, 2, 5, 10, 20, 30, 45, 58 s) réunies dans une planche.

On ne garde que des extraits courts (analyse, pas republication). Écrit analytics/dissection.md,
analytics/dissection.json et analytics/dissection-ouvertures.jpg.
"""
import json
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
veille = json.loads((ROOT / "analytics/veille.json").read_text())
TMP = Path(tempfile.mkdtemp())
FRAMES_AT = [0, 2, 5, 10, 20, 30, 45, 58]
EMOTION = re.compile(r"\b(shocking|insane|crazy|secret|truth|actually|suddenly|finally|disaster|collapse|scam|"
                     r"worst|best|massive|huge|nobody|everyone|never|always|problem|trouble|weird|strange)\b", re.I)


def pick():
    longs = [v for v in veille["outliers_long"] if v["duration_s"] >= 240][:8]
    seen = {v["id"] for v in longs}
    longs += [v for v in veille["search_long"] if v["id"] not in seen and 240 <= v["duration_s"] <= 2400][:4]
    shorts = veille["search_short"][:6]
    return longs + shorts


def ytdlp(*args):
    cmd = [sys.executable, "-m", "yt_dlp", "--quiet", "--no-warnings", "--js-runtimes", "node", *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=300)


def subtitles(vid):
    out = TMP / vid
    r = ytdlp("--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "en.*,en",
              "--sub-format", "json3", "-o", str(out), f"https://www.youtube.com/watch?v={vid}")
    files = sorted(TMP.glob(f"{vid}*.json3"), key=lambda p: ("orig" in p.name, len(p.name)))
    if not files:
        return None, (r.stderr or r.stdout)[-300:]
    manual = [f for f in files if not re.search(r"\.en(-[a-z]+)?-orig|auto", f.name)]
    f = files[0]
    data = json.loads(f.read_text())
    segs = []
    for e in data.get("events", []):
        t = "".join(s.get("utf8", "") for s in e.get("segs", []) or []).replace("\n", " ").strip()
        if t:
            segs.append((e.get("tStartMs", 0) / 1000, t))
    return {"segments": segs, "file": f.name, "manual_guess": bool(manual)}, None


def text_between(segs, a, b):
    return re.sub(r"\s+", " ", " ".join(t for s, t in segs if a <= s < b)).strip()


def words(t):
    return re.findall(r"[A-Za-z$€£0-9'%.,]+", t)


def clip(t, n):
    w = t.split()
    return " ".join(w[:n]) + (" …" if len(w) > n else "")


def analyse_text(segs, duration):
    full = re.sub(r"\s+", " ", " ".join(t for _, t in segs))
    w = words(full)
    n = max(len(w), 1)
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", full) if s.strip()]
    punct = len(sentences) > n / 60  # les sous-titres automatiques n'ont presque pas de ponctuation
    low = full.lower()
    count = lambda pat: len(re.findall(pat, low))  # noqa: E731
    mins = max(duration / 60, 0.1)
    first = text_between(segs, 0, 30)
    return {
        "mots": len(w),
        "mots_par_minute": round(len(w) / mins),
        "mots_par_phrase": round(statistics.mean(len(s.split()) for s in sentences), 1) if punct else None,
        "you_pour_100_mots": round(100 * count(r"\byou(r|'re|'ve|'ll)?\b") / n, 1),
        "i_we_pour_100_mots": round(100 * count(r"\b(i|we|i'm|we're|my|our)\b") / n, 1),
        "questions_par_minute": round(full.count("?") / mins, 2) if punct else None,
        "chiffres_par_minute": round(len(re.findall(r"\$?\d[\d,.]*%?|\b(million|billion|thousand|percent)\b", low)) / mins, 1),
        "mots_emotion_pour_100": round(100 * len(EMOTION.findall(full)) / n, 1),
        "mots_30_premieres_s": len(words(first)),
        "ouverture_30s": clip(first, 90),
        "structure": [{"a": f"{int(duration * k / 10) // 60}:{int(duration * k / 10) % 60:02d}",
                       "texte": clip(text_between(segs, duration * k / 10, duration * k / 10 + 12), 28)}
                      for k in range(1, 10)] if duration > 120 else [],
        "fin": clip(text_between(segs, max(duration - 25, 0), duration + 5), 60),
    }


def opening(vid):
    mp4 = TMP / f"{vid}.mp4"
    r = ytdlp("-f", "worst[height>=240][ext=mp4]/worst[ext=mp4]/worst", "--download-sections", "*0-62",
              "--ffmpeg-location", FFMPEG, "-o", str(mp4), f"https://www.youtube.com/watch?v={vid}")
    if not mp4.exists():
        return None, (r.stderr or r.stdout)[-300:]
    p = subprocess.run([FFMPEG, "-nostdin", "-i", str(mp4), "-t", "60", "-vf", "select='gt(scene,0.3)',showinfo",
                        "-f", "null", "-"], capture_output=True, text=True)
    cuts = len(re.findall(r"pts_time:", p.stderr))
    frames = []
    for t in FRAMES_AT:
        f = TMP / f"{vid}_{t:02d}.jpg"
        subprocess.run([FFMPEG, "-nostdin", "-y", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", "-vf", "scale=320:-2",
                        str(f)], capture_output=True)
        if f.exists():
            frames.append(f)
    return {"plans_60s": cuts + 1, "frames": frames}, None


def sheet(rows, path):
    from PIL import Image, ImageDraw, ImageFont
    W, H, L = 320, 180, 360
    img = Image.new("RGB", (L + W * len(FRAMES_AT), H * len(rows)), (18, 18, 18))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for k, (v, frames) in enumerate(rows):
        y = k * H
        lines = [f"{k + 1}. {v['channel'][:30]}", v["title"][:36], v["title"][36:72],
                 f"{v['views'] / 1e6:.1f}M vues", f"{v.get('plans_60s', '?')} plans en 60 s"]
        for j, line in enumerate(lines):
            d.text((10, y + 10 + j * 30), line, fill=(255, 200, 80) if j in (0, 4) else (230, 230, 230), font=font)
        for j, f in enumerate(frames):
            im = Image.open(f).convert("RGB")
            img.paste(im.resize((W, H)), (L + j * W, y))
            d.text((L + j * W + 6, y + 4), f"{FRAMES_AT[j]}s", fill=(255, 255, 0), font=font)
    img.save(path, quality=80)


results, rows = [], []
for v in pick():
    item = {k: v[k] for k in ("id", "title", "channel", "views", "duration_s", "kind")}
    item["multiple"] = v.get("multiple")
    subs, err = subtitles(v["id"])
    if subs:
        item.update(analyse_text(subs["segments"], v["duration_s"]))
        item["sous_titres"] = subs["file"]
    else:
        item["erreur_sous_titres"] = err
    op, err = opening(v["id"])
    if op:
        item["plans_60s"] = op["plans_60s"]
        rows.append((item, op["frames"]))
    else:
        item["erreur_video"] = err
    results.append(item)
    print(v["id"], "sous-titres" if subs else "PAS de sous-titres", "/", "ouverture" if op else "PAS de vidéo")

(ROOT / "analytics/dissection.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
if rows:
    sheet(rows, ROOT / "analytics/dissection-ouvertures.jpg")

cols = ["mots_par_minute", "mots_par_phrase", "you_pour_100_mots", "i_we_pour_100_mots", "questions_par_minute",
        "chiffres_par_minute", "mots_emotion_pour_100", "mots_30_premieres_s", "plans_60s"]
md = [f"# Dissection des vidéos qui cartonnent ({veille['generated_at'][:10]})", "",
      "Généré par analytics/dissection.py (workflow veille.yml). Planche des 60 premières secondes : "
      "`analytics/dissection-ouvertures.jpg`. Extraits courts pour l'analyse uniquement : ne jamais les reprendre.", "",
      "## Chiffres", "", "| Vidéo | Vues | Durée | " + " | ".join(cols) + " |", "|---|---|---|" + "---|" * len(cols)]
for r in results:
    md.append(f"| [{r['title'][:50]}](https://youtu.be/{r['id']}) ({r['channel']}) | {r['views'] / 1e6:.1f}M | "
              f"{r['duration_s'] // 60}:{r['duration_s'] % 60:02d} | " + " | ".join(str(r.get(c, '')) for c in cols) + " |")
for r in results:
    md += ["", f"## {r['title']} — {r['channel']}", ""]
    if "ouverture_30s" not in r:
        md.append(f"Pas de sous-titres : {r.get('erreur_sous_titres', '')[:200]}")
        continue
    md += [f"**30 premières secondes** : {r['ouverture_30s']}", ""]
    if r["structure"]:
        md += ["**Une phrase à chaque dixième** :", ""] + [f"- {s['a']} : {s['texte']}" for s in r["structure"]] + [""]
    md.append(f"**Fin** : {r['fin']}")
(ROOT / "analytics/dissection.md").write_text("\n".join(md) + "\n")
