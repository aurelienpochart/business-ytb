"""Contrôle d'une vidéo dessin animé avant rendu (BOUCLE.md, étape 7 quinquies ; demande d'aurelien du 24/12/2026).

Usage : python3 pipeline/check_cartoon.py videos/<v>
Échoue (code 1) si :
- une scène (illustration) ou un plan animé sert plus d'une fois, y compris en médaillon de carte ;
- un visuel de visuals.json renvoie à une illustration absente de cartoon.json ;
- il y a en moyenne plus de 5 s de narration par visuel (estimée à 157 mots/min si timeline.json manque) ;
- moins d'un plan sur six a une bulle de dialogue (say) ;
- un chapitre (hors dernier) ne finit pas sur une question ou une relance (« But… », « So… », « And… », « … ? »).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import narration  # noqa: E402

V = Path(sys.argv[1])
vis = json.loads((V / "visuals.json").read_text())
scenes = {s["id"] for s in json.loads((V / "cartoon.json").read_text())["scenes"]}
segs = narration.parse((V / "script.md").read_text())
problems = []

used = Counter()
for v in vis:
    p = v["props"]
    if v["type"] == "scene":
        used[p["id"]] += 1
        if p["id"] not in scenes:
            problems.append(f"{v['at']} : illustration {p['id']} absente de cartoon.json")
    for k in ("side",):
        if p.get(k):
            used[p[k]] += 1
    for k in ("left", "right"):
        if isinstance(p.get(k), dict) and p[k].get("id"):
            used[p[k]["id"]] += 1
for i, n in used.items():
    if n > 1:
        problems.append(f"illustration {i} utilisée {n} fois (déjà-vu)")

tl = V / "build" / "timeline.json"
if tl.exists() and len(json.loads(tl.read_text())["segments"]) == len(segs):
    dur = json.loads(tl.read_text())["duration"]
else:
    dur = sum(len(s["text"].split()) for s in segs) / 157 * 60
per = dur / max(1, len(vis))
if per > 5:
    problems.append(f"{per:.1f} s de narration par visuel en moyenne (viser 3 à 5 s)")

shots = [v for v in vis if v["type"] == "scene"]
says = sum(1 for v in shots if v["props"].get("say"))
if says * 6 < len(shots):
    problems.append(f"seulement {says} bulles de dialogue pour {len(shots)} plans (au moins 1 sur 6)")

chapters = {}
for s in segs:
    chapters.setdefault(s["chapter"], []).append(s["text"])
last = max(chapters)
for c, texts in chapters.items():
    if c == last:
        continue
    end = texts[-1].strip()
    if not (end.endswith("?") or re.match(r"(But|So|And|Now|Which|Hold on|Not quite|Because)\b", end)
            or re.search(r"you'll see|keep that in mind|comes back", end, re.I)):
        problems.append(f"chapitre {c} : ne finit pas sur une relance (« {end[:60]} »)")

print(f"{len(vis)} visuels, {len(shots)} plans, {sum(1 for v in shots if v['props'].get('anim'))} animés, "
      f"{says} bulles, {per:.1f} s par visuel")
for p in problems:
    print("PROBLÈME :", p)
sys.exit(1 if problems else 0)
