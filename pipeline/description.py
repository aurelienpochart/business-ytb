"""Construit la description YouTube (charte 5.5) à partir de metadata.json et de la timeline.

Usage : python pipeline/description.py videos/01-tesla  -> écrit build/description.txt
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import next_video  # noqa: E402


def stamp(t):
    t = int(t)
    return f"{t // 3600}:{t // 60 % 60:02}:{t % 60:02}" if t >= 3600 else f"{t // 60:02}:{t % 60:02}"


def image_credits(video, subject="Tesla, Inc."):
    """Crédits des images Wikimedia réellement utilisées (obligatoires pour CC BY / BY-SA)."""
    media_file = video / "media.json"
    if not media_file.exists():
        return None
    used = (video / "visuals.json").read_text()
    lines = []
    logos = False
    for m in json.loads(media_file.read_text()):
        if f'"{m["id"]}"' not in used:
            continue
        lic = m.get("license", "")
        if m["id"].startswith("logo_") or ("trademark" in (m.get("restrictions") or "") and not lic.startswith("CC BY")):
            logos = True
            continue
        if "trademark" in (m.get("restrictions") or ""):
            logos = True  # photo sous licence CC BY montrant une marque : créditée quand même
        if lic.startswith("CC BY"):
            artist = " ".join((m.get("artist") or "Unknown").split())
            lines.append(f"- {artist}, {lic}: {m['page']}")
    parts = []
    if lines:
        parts.append("Images (Wikimedia Commons)\n" + "\n".join(lines) + "\nOther images: public domain or CC0.")
    if logos:
        parts.append(
            "Logos are trademarks of their respective owners, shown for identification only. "
            f"This channel is independent and not affiliated with or endorsed by {subject} "
            "or any company mentioned."
        )
    return "\n\n".join(parts) or None


def main():
    video = Path(sys.argv[1])
    meta = json.loads((video / "metadata.json").read_text())
    timeline = json.loads((video / "build" / "timeline.json").read_text())
    starts = {}
    for seg in timeline["segments"]:
        starts.setdefault(seg["chapter"], seg["start"])
    starts[0] = 0  # YouTube exige que le premier chapitre commence à 00:00
    chapters = [f"{stamp(starts[c])} {meta['chapter_titles'][str(c)]}" for c in sorted(starts)]
    # Fin de vidéo sans YouTube Studio : la vidéo montrée dans l'écran de fin est liée ici (lien cliquable).
    nxt = next_video.load(video)
    watch = f"Watch next: {nxt['title']} {nxt['url']}" if nxt else None
    subscribe = f"Subscribe: {next_video.SUBSCRIBE_URL}"
    follow = "\n".join(x for x in (watch, subscribe) if x)
    parts = [
        meta["summary"],
        follow,
        "Chapters\n" + "\n".join(chapters),
        "Sources\n" + "\n".join(f"- {s}" for s in meta["sources"]),
        "\n".join(meta["credits"]),
        image_credits(video, meta.get("subject_company", "Tesla, Inc.")),
        "This video is for educational purposes and is not financial advice.\n"
        "Made with the help of AI tools, including a synthetic narrator voice"
        + (" and AI-generated music (Google Lyria)." if (video / "build" / "music.json").exists() else "."),
        # 3-4 hashtags en dernière ligne (22/12/2026, comme les vidéos qui cartonnent) : YouTube montre les 3 premiers
        # au-dessus du titre. Champ facultatif « hashtags » de metadata.json, ex. ["#Costco", "#BusinessExplained"].
        " ".join(meta.get("hashtags", [])[:4]) or None,
    ]
    text = "\n\n".join(p for p in parts if p) + "\n"
    if len(text.encode()) > 5000:  # le lien « Subscribe » est le premier sacrifié (bouton déjà sous la vidéo)
        parts[1] = watch
        text = "\n\n".join(p for p in parts if p) + "\n"
    size = len(text.encode())
    if size > 5000:
        sys.exit(f"Description trop longue pour YouTube : {size} octets (max 5000), lien « Watch next » compris : "
                 "raccourcir summary ou sources dans metadata.json")
    (video / "build" / "description.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
