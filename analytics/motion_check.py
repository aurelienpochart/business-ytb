"""Vérification « photos ou animation, et les personnages bougent-ils ? » sur les vidéos à millions de vues.

Demande d'aurelien (22/12/2026) : « vérifie si les vidéos qui ont des millions de vues c'est des photos ou des
animations (en style animé mais est-ce que les personnages bougent ou pas) ». Gemini (Vertex AI) lit la vidéo
YouTube publique. Une image fixe sur laquelle la caméra zoome ou glisse N'EST PAS une animation : la consigne le
dit explicitement et demande de comparer la pose des personnages d'une image à l'autre.

Passages : 0:00-0:40 et 2:00-2:40 à 4 images/s (mouvement plan par plan), puis la vidéo entière à 1 image/s
(répartition des types d'images). Shorts : 0:00-0:40 seulement. Témoin : une de nos vidéos à photos.
Usage : python3 analytics/motion_check.py id[:short] ...  -> analytics/dissection/mouvement-<id>.md + mouvement.md
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import video_dissect as vd  # noqa: E402  (réutilise l'appel Gemini ; l'import ne lance rien si __name__ != main)

OUT = vd.OUT

WINDOW = """You are checking HOW this video's images are made. Look at consecutive frames carefully.
Definitions (use the letter):
A = filmed live-action video (real camera footage, people or places filmed)
B = archive or news footage, film clips
C = still PHOTO, possibly with a camera pan or zoom (a camera moving over a still photo is NOT animation)
D = still ILLUSTRATION or drawing with only a camera pan/zoom or a slide-in (NOT animation: nothing inside moves)
E = 2D ANIMATION: drawn characters or objects that themselves move (their pose or shape changes from frame to frame)
F = 3D animation
G = motion graphics: animated charts, maps, numbers, text, icons
H = screen recording, website or app UI
I = a presenter / talking head filmed on camera
Rule: a character MOVES only if its pose changes relative to the background between frames (arm raised then
lowered, mouth open then closed, legs stepping). If the whole picture scales or slides together, it is C or D.
For each shot in this window output one JSON object. Answer with ONLY a JSON object, no prose:
{"shots": [{"start": "MM:SS", "dur_s": 2.5, "type": "E", "moving": ["mouth","eyes","head","arms","legs_walk",
"whole_cutout_slide","objects","background","none"], "what": "short English description of the motion"}],
"lip_sync": true/false, "notes": "one sentence"}"""

FULL = """Classify the WHOLE video's images with these letters: A filmed live-action, B archive/news footage,
C still photos (with or without camera pan/zoom), D still illustrations with only camera moves, E 2D animation where
characters/objects really move, F 3D animation, G motion graphics (charts, maps, text), H screen recordings,
I presenter on camera. At 1 frame per second you cannot judge subtle motion: for E vs D, say how confident you are.
Answer with ONLY a JSON object: {"pct": {"A": 0, "B": 0, "C": 0, "D": 0, "E": 0, "F": 0, "G": 0, "H": 0, "I": 0},
"recurring_characters": true/false, "style": "one sentence on the visual style", "confidence_E_vs_D": "low/medium/high"}"""


def ask(url, prompt, fps, start=None, end=None):
    text, usage, model = vd.run(url, prompt, fps, start, end)
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)), model


def main(args):
    rows = []
    for a in args:
        vid, _, kind = a.partition(":")
        url = f"https://www.youtube.com/watch?v={vid}"
        print(vid, kind or "long", flush=True)
        doc = [f"# Mouvement : {vid}", "", url, f"Vérification Gemini du {dt.date.today():%d/%m/%Y}.", ""]
        shots, lips, full = [], [], {}
        try:
            windows = [(0, 40)] if kind == "short" else [(0, 40), (120, 160)]
            for s, e in windows:
                j, model = ask(url, WINDOW, 4, s, e)
                doc += [f"## {s}-{e} s à 4 images/s ({model})", "", "```json", json.dumps(j, ensure_ascii=False, indent=1), "```", ""]
                shots += j.get("shots", [])
                lips.append(bool(j.get("lip_sync")))
            if kind != "short":
                full, model = ask(url, FULL, 1)
                doc += [f"## Vidéo entière à 1 image/s ({model})", "", "```json", json.dumps(full, ensure_ascii=False, indent=1), "```", ""]
            status = "ok"
        except Exception as e:  # noqa: BLE001
            doc.append(f"Échec : {e}")
            status = f"échec : {str(e)[:100]}"
        n = len(shots) or 1
        anim = [x for x in shots if x.get("type") in ("E", "F")]
        moving = [x for x in anim if set(x.get("moving", [])) - {"none", "whole_cutout_slide", "background"}]
        parts = {}
        for x in moving:
            for p in x.get("moving", []):
                parts[p] = parts.get(p, 0) + 1
        row = {"id": vid, "kind": kind or "long", "status": status, "shots": len(shots),
               "types": {t: sum(1 for x in shots if x.get("type") == t) for t in "ABCDEFGHI" if any(x.get("type") == t for x in shots)},
               "anim_shots_pct": round(100 * len(anim) / n), "char_motion_pct": round(100 * len(moving) / n),
               "parts": dict(sorted(parts.items(), key=lambda kv: -kv[1])), "lip_sync": any(lips),
               "full_pct": full.get("pct", {}), "style": full.get("style", "")}
        doc += ["## Résumé", "", "```json", json.dumps(row, ensure_ascii=False, indent=1), "```"]
        (OUT / f"mouvement-{vid}.md").write_text("\n".join(doc) + "\n")
        rows.append(row)
    summary = OUT / "mouvement.json"
    old = json.loads(summary.read_text()) if summary.exists() else {}
    old.update({r["id"]: r for r in rows})
    summary.write_text(json.dumps(old, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(rows, ensure_ascii=False))


# Liste du 22/12/2026 : vidéos du créneau à 1 M+ de vues (veille), 3 proches du million, 1 Short à 34 M, notre témoin.
DEFAULT = ["DDDOSfNNxRQ", "QmWyQ-BCD8E", "qxB2eeHud6Q", "4hPRHFTY08I", "-7_-eckjzfI", "6cez5OjbJOQ", "EPPkYaDoD_k",
           "7v9TuvkOX9U", "2kHyyIuY7MY", "-nALpjW4QyE", "qxm2ZViNfiE", "9AXOjHwur_w:short", "edblD8uH3qE"]

if __name__ == "__main__":
    main(sys.argv[1:] or DEFAULT)
