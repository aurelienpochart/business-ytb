"""Bilan de performance (lecture seule) : analytics/stats.json -> analytics/bilan.md.

Une ligne par vidéo publique : âge, vues, part regardée, durée vue, abonnés gagnés, source principale,
et l'expérience menée (videos/<v>/experience.json). La boucle lit ce bilan avant chaque production
(pipeline/BOUCLE.md, « Apprendre de chaque vidéo »).
"""
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "analytics/stats.json").read_text())
A = data.get("analytics", {})
now = dt.datetime.now(dt.timezone.utc)


def rows(name):
    t = A.get(name) or {}
    if "rows" not in t:
        return {}
    cols = [c["name"] for c in t["columnHeaders"]]
    return {r[0]: dict(zip(cols, r)) for r in t["rows"]}


per = rows("par_video")


def iso_secs(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def main_source(vid):
    r = rows("sources_" + vid)
    if not r:
        return ""
    top = max(r.values(), key=lambda x: x["views"])
    total = sum(x["views"] for x in r.values()) or 1
    names = {"SUBSCRIBER": "accueil/abonnements", "RELATED_VIDEO": "suggestions", "YT_SEARCH": "recherche",
             "SHORTS": "fil Shorts", "YT_CHANNEL": "page chaîne", "PLAYLIST": "playlist", "EXT_URL": "externe"}
    return f"{names.get(top['insightTrafficSourceType'], top['insightTrafficSourceType'])} {top['views'] * 100 // total} %"


lines = []
for v in data["videos"]:
    if v["privacy"] != "public":
        continue
    pub = dt.datetime.fromisoformat(v["publish_at"].replace("Z", "+00:00"))
    age = (now - pub).days
    p = per.get(v["id"], {})
    exp_file = ROOT / v["folder"] / "experience.json"
    exp = json.loads(exp_file.read_text()).get("variable", "") if exp_file.exists() else ""
    rep = ROOT / v["folder"] / "repackage.json"
    lines.append({
        "kind": "Longue" if v["kind"] == "long" else "Short", "title": v["title"], "age": age,
        "views": int(v["stats"].get("viewCount", 0)), "pct": p.get("averageViewPercentage"),
        "avd": p.get("averageViewDuration"), "dur": iso_secs(v.get("duration")), "subs": p.get("subscribersGained", 0),
        "src": main_source(v["id"]) if v["kind"] == "long" else "", "exp": exp,
        "repack": "oui" if rep.exists() and json.loads(rep.read_text()).get("done") else "",
    })


def table(kind):
    sel = sorted([l for l in lines if l["kind"] == kind], key=lambda l: -l["views"])
    out = ["| Vidéo | Âge (j) | Vues | Vues/jour | % regardé | Durée vue | Abonnés | Source principale | Expérience | Réemballée |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for l in sel:
        pct = f"{l['pct']:.0f} %" if l["pct"] is not None else "?"
        avd = f"{l['avd'] // 60}:{l['avd'] % 60:02d}" if l["avd"] is not None else "?"
        out.append(f"| {l['title'][:60]} | {l['age']} | {l['views']} | {l['views'] / max(l['age'], 1):.1f} | {pct} | {avd} | {l['subs']} | {l['src']} | {l['exp']} | {l['repack']} |")
    return "\n".join(out), sel


def median(xs):
    xs = sorted(x for x in xs if x is not None)
    return xs[len(xs) // 2] if xs else None


md = [f"# Bilan de performance ({now:%d/%m/%Y %H:%M} UTC)", "",
      "Généré par analytics/learn.py depuis analytics/stats.json. Ne pas modifier à la main : les conclusions vont dans config/lecons.md.", ""]
for kind in ("Longue", "Short"):
    t, sel = table(kind)
    mv, mp = median([l["views"] for l in sel]), median([l["pct"] for l in sel])
    md += [f"## {'Vidéos longues' if kind == 'Longue' else 'Shorts'} ({len(sel)})", "",
           f"Médiane : {mv} vues, {mp:.0f} % regardé." if mp is not None else f"Médiane : {mv} vues.", "", t, ""]
src = rows("sources_de_trafic")
if src:
    total = sum(x["views"] for x in src.values()) or 1
    md += ["## Sources de trafic (chaîne)", ""] + [f"- {k} : {x['views']} vues ({x['views'] * 100 // total} %)" for k, x in sorted(src.items(), key=lambda kv: -kv[1]["views"])] + [""]
(ROOT / "analytics/bilan.md").write_text("\n".join(md))
print("\n".join(md[:12]))
