"""Entretien de la chaîne sans YouTube Studio (pipeline/BOUCLE.md) :
1. playlists de config/playlists.json (création si absentes, ajout des vidéos manquantes) ;
2. bande-annonce pour les non-abonnés = vidéo longue publique la plus vue ;
3. commentaires : liste des fils sans réponse de la chaîne -> analytics/comments.json ;
4. réponses de config/replies.json publiées une fois (champ « posted »).
"""
import json
import sys
import time
import urllib.error
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

from upload_youtube import EXPECTED_CHANNEL, access_token, request

ROOT = Path(__file__).resolve().parent.parent
API = "https://www.googleapis.com/youtube/v3/"
token = access_token()


def call(method, path, params=None, body=None):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode() if body is not None else None
    with request(method, url, token, data, {"Content-Type": "application/json; charset=UTF-8"} if data else None) as r:
        raw = r.read()
    return json.loads(raw) if raw else {}


def pages(path, params):
    token_page = None
    while True:
        p = dict(params, maxResults=50, **({"pageToken": token_page} if token_page else {}))
        res = call("GET", path, p)
        yield from res.get("items", [])
        token_page = res.get("nextPageToken")
        if not token_page:
            return


calendar = json.loads((ROOT / "config/calendar.json").read_text())["items"]
ids = {i["folder"]: i["video_id"] for i in calendar if i.get("video_id")}
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def playlists():
    cfg = json.loads((ROOT / "config/playlists.json").read_text())
    existing = {p["snippet"]["title"]: p["id"] for p in pages("playlists", {"part": "snippet", "mine": "true"})}
    for pl in cfg["playlists"]:
        pid = existing.get(pl["title"])
        if not pid:
            pid = call("POST", "playlists", {"part": "snippet,status"}, {
                "snippet": {"title": pl["title"], "description": pl.get("description", ""), "defaultLanguage": "en"},
                "status": {"privacyStatus": "public"}})["id"]
            print(f"Playlist créée : {pl['title']}")
        try:
            have = {i["contentDetails"]["videoId"] for i in pages("playlistItems", {"part": "contentDetails", "playlistId": pid})}
        except urllib.error.HTTPError as e:
            if e.code != 404:  # playlist toute neuve : pas encore lisible, elle est vide
                raise
            have = set()
        for folder in pl["items"]:
            vid = ids.get(folder)
            if not vid:
                print(f"  {folder} : pas encore d'ID YouTube, ignoré")
            elif vid not in have:
                for attempt in range(4):
                    try:
                        call("POST", "playlistItems", {"part": "snippet"},
                             {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
                        print(f"  + {folder} -> {pl['title']}")
                        break
                    except urllib.error.HTTPError as e:
                        if e.code != 404 or attempt == 3:
                            raise
                        time.sleep(10)  # playlist toute neuve : laisser YouTube la propager


def trailer():
    longs = [i["video_id"] for i in calendar if i["kind"] == "long" and i.get("video_id")]
    vids = []
    for k in range(0, len(longs), 50):
        vids += call("GET", "videos", {"part": "statistics,status", "id": ",".join(longs[k:k + 50])}).get("items", [])
    public = [v for v in vids if v["status"]["privacyStatus"] == "public"]
    if not public:
        return
    best = max(public, key=lambda v: int(v["statistics"].get("viewCount", 0)))["id"]
    ch = call("GET", "channels", {"part": "brandingSettings", "id": EXPECTED_CHANNEL})["items"][0]
    branding = ch["brandingSettings"]
    if branding.get("channel", {}).get("unsubscribedTrailer") == best:
        print(f"Bande-annonce déjà à jour : {best}")
        return
    branding.setdefault("channel", {})["unsubscribedTrailer"] = best
    branding.pop("image", None)  # champ en lecture seule
    call("PUT", "channels", {"part": "brandingSettings"}, {"id": EXPECTED_CHANNEL, "brandingSettings": branding})
    print(f"Bande-annonce : {best}")


def comments():
    threads = []
    for t in pages("commentThreads", {"part": "snippet,replies", "allThreadsRelatedToChannelId": EXPECTED_CHANNEL, "order": "time"}):
        top = t["snippet"]["topLevelComment"]["snippet"]
        replies = (t.get("replies") or {}).get("comments", [])
        answered = any(r["snippet"].get("authorChannelId", {}).get("value") == EXPECTED_CHANNEL for r in replies)
        if top.get("authorChannelId", {}).get("value") == EXPECTED_CHANNEL:
            continue
        threads.append({"thread_id": t["id"], "video_id": t["snippet"].get("videoId"), "author": top.get("authorDisplayName"),
                        "text": top.get("textOriginal"), "published_at": top.get("publishedAt"), "likes": top.get("likeCount", 0),
                        "answered": answered})
    (ROOT / "analytics/comments.json").write_text(json.dumps({"generated_at": now, "threads": threads}, indent=1, ensure_ascii=False) + "\n")
    print(f"Commentaires : {len(threads)} fils, {sum(not t['answered'] for t in threads)} sans réponse")


def replies():
    path = ROOT / "config/replies.json"
    cfg = json.loads(path.read_text())
    changed = False
    for r in cfg["replies"]:
        if r.get("posted") or not r.get("text", "").strip():
            continue
        # Commentaire de la chaîne sous une vidéo (question aux spectateurs, 22/12/2026) : { "video_id", "text",
        # "not_before" } ; publié seulement une fois la vidéo sortie (not_before = sa date de publication).
        if r.get("video_id") and not r.get("thread_id"):
            if r.get("not_before") and r["not_before"] > now:
                continue
            target = r["video_id"]
            body = {"snippet": {"videoId": target, "topLevelComment": {"snippet": {"textOriginal": r["text"].strip()}}}}
            endpoint = "commentThreads"
        else:
            target = r["thread_id"]
            body = {"snippet": {"parentId": target, "textOriginal": r["text"].strip()}}
            endpoint = "comments"
        try:
            res = call("POST", endpoint, {"part": "snippet"}, body)
            r["posted"] = {"id": res["id"], "at": now}
            print(f"Commentaire publié sur {target}")
        except urllib.error.HTTPError as e:
            r["error"] = f"{e.code} {e.read().decode()[:200]}"
            print(f"Commentaire refusé sur {target} : {r['error']}")
        changed = True
    if changed:
        path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")


failed = []
for step in (playlists, trailer, replies, comments):
    try:
        step()
    except urllib.error.HTTPError as e:
        failed.append(step.__name__)
        print(f"{step.__name__} : erreur {e.code} {e.read().decode()[:300]}")
if failed:
    sys.exit(f"Étapes en échec : {', '.join(failed)}")
