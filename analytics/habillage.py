"""Habillage des vidéos qui cartonnent (lecture seule) : tout ce qui entoure la vidéo.

Demande d'aurelien (22/12/2026) : « regarde aussi les miniatures, les descriptions, bref tout ».
Pour les outliers longs de analytics/veille.json et nos 6 dernières vidéos longues :
titre, description complète (structure : première ligne, chapitres, liens, sources, hashtags, sponsor),
tags, catégorie, langue, sous-titres, heure et jour de publication, durée, miniature (URL maxres),
5 commentaires les plus pertinents (et si l'auteur de la chaîne a répondu ou commenté), rythme de
publication et nombre de playlists de chaque chaîne de référence.
Écrit analytics/habillage.json et analytics/habillage.md (~200 unités de quota).
"""
import datetime as dt
import json
import re
import statistics
import sys
import urllib.error
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from upload_youtube import access_token, request  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
API = "https://www.googleapis.com/youtube/v3/"
token = access_token()
veille = json.loads((ROOT / "analytics/veille.json").read_text())
DAYS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]


def get(path, **params):
    try:
        with request("GET", API + path + "?" + urllib.parse.urlencode(params), token) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"items": [], "error": f"{e.code} {e.read().decode()[:160]}"}


def describe(desc):
    lines = [x for x in desc.splitlines()]
    chapters = [x for x in lines if re.match(r"^\s*\(?\d{1,2}:\d{2}", x)]
    return {
        "caracteres": len(desc),
        "premiere_ligne": next((x for x in lines if x.strip()), ""),
        "chapitres": len(chapters),
        "liens": len(re.findall(r"https?://", desc)),
        "hashtags": re.findall(r"#\w+", desc)[:8],
        "sponsor": bool(re.search(r"sponsor|use code|promo code|partner|brilliant|nordvpn|ground news|% off", desc, re.I)),
        "sources": bool(re.search(r"source|reference|bibliograph", desc, re.I)),
        "abonnement": bool(re.search(r"subscribe", desc, re.I)),
        "patreon_membres": bool(re.search(r"patreon|join this channel|membership", desc, re.I)),
    }


def comments(vid, channel_id):
    data = get("commentThreads", part="snippet", videoId=vid, order="relevance", maxResults=8, textFormat="plainText")
    out, creator = [], False
    for t in data.get("items", []):
        top = t["snippet"]["topLevelComment"]["snippet"]
        by_creator = top.get("authorChannelId", {}).get("value") == channel_id
        creator = creator or by_creator
        out.append({"likes": top.get("likeCount", 0), "texte": top["textDisplay"][:220], "par_la_chaine": by_creator,
                    "reponses": t["snippet"].get("totalReplyCount", 0)})
    return out[:5], creator, data.get("error")


def videos(ids):
    res = []
    for k in range(0, len(ids), 50):
        data = get("videos", part="snippet,contentDetails,statistics,topicDetails", id=",".join(ids[k:k + 50]))
        for v in data.get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            pub = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            th = sn.get("thumbnails", {})
            com, creator, err = comments(v["id"], sn["channelId"])
            res.append({
                "id": v["id"], "titre": sn["title"], "chaine": sn["channelTitle"], "chaine_id": sn["channelId"],
                "vues": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)),
                "commentaires": int(st.get("commentCount", 0)),
                "publie": f"{DAYS[pub.weekday()]} {pub:%d/%m/%Y %H:%M} UTC", "heure_utc": pub.hour, "jour": pub.weekday(),
                "duree": v["contentDetails"]["duration"], "sous_titres": v["contentDetails"].get("caption"),
                "categorie": sn.get("categoryId"), "tags": sn.get("tags", [])[:25], "nb_tags": len(sn.get("tags", [])),
                "langue": sn.get("defaultAudioLanguage"),
                "miniature": (th.get("maxres") or th.get("high") or {}).get("url"),
                "description": sn.get("description", "")[:2500], "analyse_description": describe(sn.get("description", "")),
                "top_commentaires": com, "la_chaine_commente": creator, "erreur_commentaires": err,
            })
    return res


ref_ids = [v["id"] for v in veille["outliers_long"][:12]]
ours_ids = []
stats = ROOT / "analytics/stats.json"
if stats.exists():
    ours = sorted([x for x in json.loads(stats.read_text())["videos"] if x["kind"] == "long" and x["privacy"] == "public"],
                  key=lambda x: x["publish_at"] or "", reverse=True)[:6]
    ours_ids = [x["id"] for x in ours]
ref, mine = videos(ref_ids), videos(ours_ids)

# Rythme de publication et playlists des chaînes de référence
pl, rythme = {}, {}
for c in veille["channels"]:
    d = get("playlists", part="id", channelId=c["id"], maxResults=50)
    pl[c["title"]] = len(d.get("items", []))
    ch = get("channels", part="contentDetails", id=c["id"]).get("items", [])
    if not ch:
        continue
    items = get("playlistItems", part="contentDetails", maxResults=30,
                playlistId=ch[0]["contentDetails"]["relatedPlaylists"]["uploads"]).get("items", [])
    dates = sorted(dt.datetime.fromisoformat(i["contentDetails"]["videoPublishedAt"].replace("Z", "+00:00"))
                   for i in items if i["contentDetails"].get("videoPublishedAt"))
    if len(dates) > 2:
        gaps = [(b - a).total_seconds() / 86400 for a, b in zip(dates, dates[1:])]
        rythme[c["title"]] = round(7 / max(statistics.median(gaps), 0.1), 1)

out = {"generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "references": ref, "nous": mine,
       "playlists_par_chaine": pl, "videos_par_semaine": rythme}
(ROOT / "analytics/habillage.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


def summary(vs):
    if not vs:
        return {}
    a = [v["analyse_description"] for v in vs]
    n = len(vs)
    return {
        "vidéos": n,
        "description (caractères, médiane)": int(statistics.median(x["caracteres"] for x in a)),
        "% avec chapitres": round(100 * sum(1 for x in a if x["chapitres"] >= 3) / n),
        "% avec sources": round(100 * sum(1 for x in a if x["sources"]) / n),
        "% avec sponsor": round(100 * sum(1 for x in a if x["sponsor"]) / n),
        "% avec hashtags": round(100 * sum(1 for x in a if x["hashtags"]) / n),
        "liens (médiane)": statistics.median(x["liens"] for x in a),
        "tags (médiane)": statistics.median(v["nb_tags"] for v in vs),
        "% où la chaîne commente": round(100 * sum(1 for v in vs if v["la_chaine_commente"]) / n),
        "commentaires pour 1 000 vues": round(1000 * sum(v["commentaires"] for v in vs) / max(1, sum(v["vues"] for v in vs)), 2),
        "likes pour 1 000 vues": round(1000 * sum(v["likes"] for v in vs) / max(1, sum(v["vues"] for v in vs)), 1),
        "heures de publication (UTC)": sorted(v["heure_utc"] for v in vs),
        "jours": [DAYS[v["jour"]] for v in vs],
    }


md = [f"# Habillage des vidéos qui cartonnent ({out['generated_at'][:10]})", "",
      "Généré par analytics/habillage.py (workflow veille.yml). Miniatures : liens ci-dessous et planche "
      "analytics/veille-miniatures.jpg.", "", "## Comparaison", "", "| | Vidéos qui cartonnent | Nous |", "|---|---|---|"]
sr, sm = summary(ref), summary(mine)
for k in sr:
    md.append(f"| {k} | {sr[k]} | {sm.get(k, '')} |")
md += ["", "Playlists par chaîne de référence : " + ", ".join(f"{k} {v}" for k, v in pl.items()),
       "", "Vidéos par semaine (30 dernières, Shorts compris) : " + ", ".join(f"{k} {v}" for k, v in rythme.items()), ""]
for title, vs in (("Vidéos qui cartonnent", ref), ("Nos vidéos", mine)):
    md += [f"## {title}", ""]
    for v in vs:
        a = v["analyse_description"]
        md += [f"### {v['titre']} — {v['chaine']} ({v['vues']:,} vues)", "",
               f"- Publiée {v['publie']}, durée {v['duree']}, catégorie {v['categorie']}, sous-titres {v['sous_titres']}, "
               f"{v['nb_tags']} tags : {', '.join(v['tags'][:12])}",
               f"- Miniature : {v['miniature']}",
               f"- Description : {a['caracteres']} caractères, {a['chapitres']} chapitres, {a['liens']} liens, sources {a['sources']}, "
               f"sponsor {a['sponsor']}, hashtags {' '.join(a['hashtags'])}",
               f"- Première ligne : « {a['premiere_ligne'][:200]} »",
               f"- {v['commentaires']} commentaires, {v['likes']} likes ; la chaîne commente : {v['la_chaine_commente']}",
               "- Commentaires les plus pertinents :"]
        md += [f"  - ({c['likes']} likes{', CHAÎNE' if c['par_la_chaine'] else ''}) {c['texte'][:200]}" for c in v["top_commentaires"]]
        md += ["", "<details><summary>Description (début)</summary>", "", "```", v["description"][:1500], "```", "</details>", ""]
(ROOT / "analytics/habillage.md").write_text("\n".join(md) + "\n")
print(f"{len(ref)} références, {len(mine)} des nôtres")
