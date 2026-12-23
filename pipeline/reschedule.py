"""Change la date de sortie de vidéos déjà envoyées (avancer, reculer ou déprogrammer), et tient le calendrier.

Lit config/reschedule.json : {"items": [{"folder": "videos/16-cinema", "publish_at": "2026-12-25T15:00:00Z"},
                                         {"folder": "videos/15-returns", "publish_at": "none"}]}
- publish_at = date ISO : la vidéo reste privée et YouTube la publie à cette date ;
- publish_at = "none" : la vidéo reste privée, sans date (rien n'est supprimé).
Relit le statut actuel et le renvoie à l'identique (licence, enfants, contenu synthétique…) en changeant seulement
la date, relit pour vérifier, puis met à jour config/calendar.json (build/youtube.json de la vidéo aussi).
Ne touche jamais une vidéo déjà publique. Les entrées traitées reçoivent "done".
"""
import json
import sys
import time
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schedule  # noqa: E402
from set_synthetic import API, WRITABLE, status  # noqa: E402
from upload_youtube import access_token, request  # noqa: E402

ROOT = schedule.ROOT
CFG = ROOT / "config" / "reschedule.json"


def main():
    cfg = json.loads(CFG.read_text())
    cal = {i["folder"]: i for i in schedule._load()["items"]}
    token = None
    failed = False
    for item in cfg["items"]:
        if item.get("done"):
            continue
        folder = schedule.norm(item["folder"])
        entry = cal.get(folder)
        if not entry or not entry.get("video_id"):
            print(f"{folder} : absent du calendrier, ignoré")
            failed = True
            continue
        vid = entry["video_id"]
        want = None if item["publish_at"] == "none" else schedule._parse(item["publish_at"])
        if want and want <= schedule._now():
            print(f"{folder} : date passée {item['publish_at']}, ignoré")
            failed = True
            continue
        token = token or access_token()
        cur = status(token, vid)
        if cur.get("privacyStatus") != "private":
            print(f"{folder} ({vid}) : déjà {cur.get('privacyStatus')}, on n'y touche pas")
            failed = True
            continue
        body = {k: cur[k] for k in WRITABLE if k in cur and k != "publishAt"}
        if "selfDeclaredMadeForKids" not in body:
            body["selfDeclaredMadeForKids"] = cur.get("madeForKids", False)
        body["privacyStatus"] = "private"
        if want:
            body["publishAt"] = schedule.rfc3339(want)
        # Pour retirer la date, YouTube ignore un publishAt absent : on essaie null, puis "".
        tries = [body] if want else [dict(body, publishAt=None), dict(body, publishAt="")]
        for b in tries:
            try:
                request("PUT", f"{API}?part=status", token, json.dumps({"id": vid, "status": b}).encode(),
                        {"Content-Type": "application/json"})
            except urllib.error.HTTPError as e:
                print(f"{folder} ({vid}) : essai publishAt={b.get('publishAt')!r} HTTP {e.code} {e.read().decode()[:300]}")
                continue
            for _ in range(5):  # la relecture peut renvoyer l'ancienne valeur quelques secondes
                after = status(token, vid)
                got = after.get("publishAt")
                if (want and got and schedule._parse(got) == want) or (not want and not got):
                    break
                time.sleep(4)
            if (want and got and schedule._parse(got) == want) or (not want and not got):
                break
            print(f"{folder} ({vid}) : essai publishAt={b.get('publishAt')!r} sans effet")
        else:
            after = status(token, vid)
        got = after.get("publishAt")
        ok = after.get("privacyStatus") == "private" and (
            (want is None and not got) or (want and got and schedule._parse(got) == want))
        print(f"{folder} ({vid}) : {'OK' if ok else 'À VÉRIFIER'} avant {cur.get('publishAt')} après {got}")
        if not ok:
            failed = True
            continue
        schedule.record(folder, entry["kind"], vid, want)
        yt = ROOT / folder / "build" / "youtube.json"
        if yt.exists():
            d = json.loads(yt.read_text())
            d["publish_at"] = schedule.rfc3339(want) if want else None
            yt.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
        item["done"] = True
    CFG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
