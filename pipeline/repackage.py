"""Réemballage d'une vidéo déjà publiée : nouveau titre et, si demandé, nouvelle miniature (pipeline/BOUCLE.md).

Usage : python3 repackage.py videos/<v> [miniature.png]
Lit videos/<v>/repackage.json : {"title": "...", "thumbnail": true|false}. Une seule fois par vidéo :
l'ancien titre et la date sont gardés dans repackage.json (champ "done") et un second passage ne fait rien.
"""
import datetime as dt
import json
import sys
from pathlib import Path

from upload_youtube import access_token, request


def find_video_id(folder):
    yt = folder / "build" / "youtube.json"
    if yt.exists():
        return json.loads(yt.read_text())["video_id"]
    cal = json.loads((Path(__file__).resolve().parent.parent / "config/calendar.json").read_text())["items"]
    rel = folder.resolve().relative_to(Path(__file__).resolve().parent.parent).as_posix()
    return next(i["video_id"] for i in cal if i["folder"] == rel and i.get("video_id"))


def main():
    folder = Path(sys.argv[1])
    thumb = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    cfg_path = folder / "repackage.json"
    cfg = json.loads(cfg_path.read_text())
    if cfg.get("done"):
        sys.exit(f"Déjà réemballée le {cfg['done']['at']} : rien à faire (une seule fois par vidéo).")
    title = cfg["title"].strip()
    if not 10 <= len(title) <= 100:
        sys.exit(f"Titre de {len(title)} caractères : il en faut 10 à 100.")
    video_id = find_video_id(folder)
    token = access_token()
    with request("GET", f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={video_id}", token) as r:
        snippet = json.load(r)["items"][0]["snippet"]
    old_title = snippet["title"]
    body = {"id": video_id, "snippet": {k: snippet[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in snippet}}
    body["snippet"]["title"] = title
    request("PUT", "https://www.googleapis.com/youtube/v3/videos?part=snippet", token, json.dumps(body).encode(),
            {"Content-Type": "application/json; charset=UTF-8"}).close()
    print(f"Titre : « {old_title} » -> « {title} »")
    if cfg.get("thumbnail") and thumb:
        request("POST", f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}",
                token, thumb.read_bytes(), {"Content-Type": "image/png"}).close()
        print("Nouvelle miniature envoyée")
    # Titre local à jour (metadata.json), ancien titre gardé pour comparer à J+7.
    meta_path = folder / "metadata.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        meta["title"] = title
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    cfg["done"] = {"at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "old_title": old_title,
                   "thumbnail": bool(cfg.get("thumbnail") and thumb)}
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
