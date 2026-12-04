"""Lecture seule : statistiques de toutes les vidéos du calendrier (aucune modification de la chaîne).

Écrit analytics/stats.json :
- videos : vues, likes, commentaires publics de chaque vidéo (API Data, droit youtube.force-ssl) ;
- analytics : par vidéo, durée moyenne vue, % vu, abonnés gagnés ; sources de trafic de la chaîne
  et de chaque vidéo longue (API YouTube Analytics, droit yt-analytics.readonly). Chaque requête qui
  échoue est notée avec son erreur, sans faire échouer le reste.
"""
import datetime as dt
import json
import sys
import urllib.error
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from upload_youtube import access_token, request  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
cal = json.loads((ROOT / "config/calendar.json").read_text())["items"]
token = access_token()
today = dt.date.today()
start = "2026-10-15"
end = today.isoformat()
out = {"generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "videos": [], "channel": None, "analytics": {}}


def get(url):
    with request("GET", url, token) as r:
        return json.load(r)


def report(name, **params):
    q = {"ids": "channel==MINE", "startDate": start, "endDate": end, **params}
    try:
        out["analytics"][name] = get("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q))
    except urllib.error.HTTPError as e:
        out["analytics"][name] = {"error": e.code, "body": e.read().decode()[:400]}


out["channel"] = get("https://www.googleapis.com/youtube/v3/channels?part=statistics,snippet&mine=true")["items"]
ids = [i["video_id"] for i in cal if i.get("video_id")]
for k in range(0, len(ids), 50):
    data = get("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails,status&id=" + ",".join(ids[k:k + 50]))
    for v in data.get("items", []):
        meta = next(i for i in cal if i.get("video_id") == v["id"])
        out["videos"].append({
            "id": v["id"], "kind": meta["kind"], "folder": meta["folder"], "publish_at": meta["publish_at"],
            "title": v["snippet"]["title"], "duration": v["contentDetails"]["duration"],
            "privacy": v["status"]["privacyStatus"], "stats": v.get("statistics", {}),
            # Contrôle après envoi : rejet, échec, restriction d'âge ou de pays.
            "upload_status": v["status"].get("uploadStatus"), "rejection": v["status"].get("rejectionReason"),
            "failure": v["status"].get("failureReason"), "age_restricted": v["contentDetails"].get("contentRating", {}).get("ytRating") == "ytAgeRestricted",
            "region_restriction": v["contentDetails"].get("regionRestriction"),
        })

report("par_video", dimensions="video", metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes", sort="-views", maxResults="200")
# Impressions et CTR de la miniature : non disponibles dans l'API YouTube Analytics (seulement dans Studio).
report("sources_de_trafic", dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched", sort="-views")
report("par_jour", dimensions="day", metrics="views,estimatedMinutesWatched,subscribersGained", sort="day")
report("pays", dimensions="country", metrics="views", sort="-views", maxResults="15")

# Sources de trafic de chaque vidéo longue (l'API refuse la combinaison vidéo x source en une requête).
for v in out["videos"]:
    if v["kind"] == "long":
        report("sources_" + v["id"], dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched",
               filters="video==" + v["id"], sort="-views")

(ROOT / "analytics/stats.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
ok = [k for k, v in out["analytics"].items() if "error" not in v]
print(f"{len(out['videos'])} vidéos ; rapports Analytics lus : {ok or 'aucun (droit yt-analytics.readonly manquant ?)'}")
for k, v in out["analytics"].items():
    if "error" in v:
        print(f"  {k} : erreur {v['error']} {v['body'][:160]}")
