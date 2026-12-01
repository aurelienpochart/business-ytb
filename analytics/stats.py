"""Lecture seule : statistiques publiques de toutes les vidéos du calendrier (aucune modification de la chaîne)."""
import json, sys, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from upload_youtube import access_token, request  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
cal = json.loads((ROOT / "config/calendar.json").read_text())["items"]
token = access_token()
out = {"videos": [], "channel": None, "analytics": None}

def get(url):
    with request("GET", url, token) as r:
        return json.load(r)

out["channel"] = get("https://www.googleapis.com/youtube/v3/channels?part=statistics,snippet,brandingSettings&mine=true")["items"]
ids = [i["video_id"] for i in cal if i.get("video_id")]
for k in range(0, len(ids), 50):
    data = get("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails,status&id=" + ",".join(ids[k:k+50]))
    for v in data.get("items", []):
        meta = next(i for i in cal if i.get("video_id") == v["id"])
        out["videos"].append({
            "id": v["id"], "kind": meta["kind"], "folder": meta["folder"], "publish_at": meta["publish_at"],
            "title": v["snippet"]["title"], "duration": v["contentDetails"]["duration"],
            "privacy": v["status"]["privacyStatus"], "tags": v["snippet"].get("tags", []),
            "stats": v.get("statistics", {}),
        })
# Analytics (sources de trafic, rétention) : nécessite le droit yt-analytics.readonly, sans doute absent.
try:
    out["analytics"] = get("https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=2026-10-15&endDate=2026-12-01&metrics=views,estimatedMinutesWatched&dimensions=insightTrafficSourceType")
except urllib.error.HTTPError as e:
    out["analytics"] = {"error": e.code, "body": e.read().decode()[:500]}
(ROOT / "analytics/stats.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps({"n": len(out["videos"]), "analytics": out["analytics"]})[:800])
