"""Dissection image + son des vidéos qui cartonnent, par Gemini sur Vertex AI (lecture seule).

Demande d'aurelien (22/12/2026) : « décortique la vidéo image par image plus le son, prends absolument tout
en compte ». YouTube bloque le téléchargement depuis GitHub Actions ; Gemini lit directement une vidéo YouTube
publique (fileUri = adresse YouTube), image et son, sans téléchargement de notre côté.

Pour chaque vidéo, deux passages :
1. l'ouverture (0 à 90 s) à 5 images/s : chaque plan, ce qu'on voit, texte à l'écran, mouvement, transition,
   voix, musique et effets sonores ;
2. la vidéo entière à 1 image/s : structure, rythme de montage par section, types d'images, voix, musique,
   design sonore, habillage, fin.
On peut ajouter nos propres vidéos pour comparer (même grille).

Usage : python3 analytics/video_dissect.py [id ...]  (sans argument : 3 premiers outliers longs de
analytics/veille.json + 1 Short + notre dernière vidéo longue publique).
Écrit analytics/dissection/<id>.md et analytics/dissection/index.md. Coût : quelques centimes par vidéo (Flash).
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analytics/dissection"
OUT.mkdir(parents=True, exist_ok=True)
TOKEN = os.environ["GOOGLE_ACCESS_TOKEN"]
PROJECT = os.environ.get("GOOGLE_PROJECT", "business-ytb")
MODELS = [m for m in os.environ.get("DISSECT_MODELS", "").split(",") if m] or [
    "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3-flash", "gemini-2.5-flash"]

OPENING = """You are a YouTube video editor and scriptwriter studying why this video performs. Analyse the OPENING
(0:00 to 1:30) shot by shot, using what you SEE and HEAR. Do not transcribe more than 12 consecutive words.
Answer in French, in Markdown:
## Ouverture plan par plan
A table with one row per shot: | début (MM:SS) | durée (s) | ce qu'on voit (type d'image : vidéo filmée,
archive, photo animée, animation 2D/3D, graphique, capture d'écran, visage) | texte à l'écran (mots exacts,
taille, couleur, position) | mouvement / effet (zoom, pan, cut, transition) | voix (idée dite, max 12 mots
cités) | musique et effets sonores |
Then:
- nombre de plans entre 0:00 et 0:30, entre 0:30 et 1:30 ; durée moyenne d'un plan ;
- à quelle seconde la question ou la promesse centrale est dite, et comment elle est montrée à l'image ;
- la voix : homme/femme, âge apparent, humaine ou synthétique (indices), débit (mots/min estimé), énergie,
  intonation, pauses ;
- la musique : style, tempo, volume par rapport à la voix, moments où elle change ou s'arrête ;
- les effets sonores (whoosh, clics, impacts, ambiances) et où ils tombent ;
- 5 procédés précis qui retiennent le spectateur dans ces 90 secondes."""

FULL = """You are a YouTube video editor and scriptwriter studying why this video performs. Analyse the WHOLE
video, image and sound. Do not transcribe more than 12 consecutive words. Answer in French, in Markdown:
## Structure
Table: | section | début–fin (MM:SS) | ce qui s'y passe | nombre approximatif de plans | type d'images dominant |
musique |
## Image
- part de chaque type d'image (vidéo filmée, archives, photos animées, animation, graphiques, texte seul,
  visages) en % approximatif ;
- habillage : polices, couleurs, style des titres et des chiffres à l'écran, cartes, graphiques (comment ils
  apparaissent et bougent) ;
- rythme : durée moyenne d'un plan au début, au milieu, à la fin ; plus long plan fixe ;
- comment les chiffres sont montrés à l'écran ;
- présence d'un visage humain ou d'un présentateur.
## Son
- voix : humaine ou synthétique, ton, débit, variations, pauses ; enregistrement (proche, réverbération) ;
- musique : nombre de morceaux, styles, changements aux transitions, silences volontaires ;
- effets sonores et ambiances ;
- mixage : volume musique / voix.
## Fin
Ce qui se passe dans les 45 dernières secondes (image, son, appel à l'action, écran de fin).
## 10 procédés à copier en esprit
Dix procédés concrets, chacun avec un timecode d'exemple."""


def call(model, video_url, prompt, fps, start=None, end=None):
    meta = {"fps": fps}
    if start is not None:
        meta["startOffset"] = f"{start}s"
        meta["endOffset"] = f"{end}s"
    body = {
        "contents": [{"role": "user", "parts": [
            {"fileData": {"fileUri": video_url, "mimeType": "video/*"}, "videoMetadata": meta},
            {"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 16000},
    }
    url = (f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/"
           f"{model}:generateContent")
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        data = json.load(r)
    parts = data["candidates"][0]["content"]["parts"]
    usage = data.get("usageMetadata", {})
    return "".join(p.get("text", "") for p in parts), usage


def run(video_url, prompt, fps, start=None, end=None):
    last = None
    for model in MODELS:
        for attempt in range(2):
            try:
                text, usage = call(model, video_url, prompt, fps, start, end)
                return text, usage, model
            except urllib.error.HTTPError as e:
                last = f"{model}: {e.code} {e.read().decode()[:300]}"
                print("  ", last)
                if e.code in (404, 400):
                    break  # modèle absent ou requête refusée : modèle suivant
                time.sleep(20)
    raise RuntimeError(last)


def targets():
    if len(sys.argv) > 1:
        return [{"id": i, "title": "", "channel": "", "views": 0} for i in sys.argv[1:]]
    v = json.loads((ROOT / "analytics/veille.json").read_text())
    picks = [x for x in v["outliers_long"] if x["duration_s"] >= 240][:3]
    picks += v["search_short"][:1]
    stats = ROOT / "analytics/stats.json"
    if stats.exists():
        ours = [x for x in json.loads(stats.read_text())["videos"] if x["kind"] == "long" and x["privacy"] == "public"]
        ours.sort(key=lambda x: x["publish_at"] or "", reverse=True)
        if ours:
            picks.append({"id": ours[0]["id"], "title": ours[0]["title"], "channel": "The Cost Curve (nous)",
                          "views": int(ours[0]["stats"].get("viewCount", 0))})
    return picks


def main():
    index = []
    for t in targets():
        vid = t["id"]
        url = f"https://www.youtube.com/watch?v={vid}"
        print(vid, t.get("title"))
        doc = [f"# {t.get('title') or vid}", "", f"{t.get('channel', '')} · {t.get('views', 0):,} vues · {url}",
               f"Analyse Gemini du {dt.date.today():%d/%m/%Y} (vidéo lue par Gemini, image et son).", ""]
        try:
            a, ua, ma = run(url, OPENING, 5, 0, 90)
            doc += [f"_Ouverture : 0:00-1:30 à 5 images/s, modèle {ma}, {ua.get('promptTokenCount', '?')} jetons._", "", a, ""]
            b, ub, mb = run(url, FULL, 1)
            doc += [f"_Vidéo entière : 1 image/s, modèle {mb}, {ub.get('promptTokenCount', '?')} jetons._", "", b]
            status = "ok"
        except Exception as e:  # noqa: BLE001
            doc.append(f"Échec : {e}")
            status = f"échec : {str(e)[:120]}"
        (OUT / f"{vid}.md").write_text("\n".join(doc) + "\n")
        index.append(f"- [{t.get('title') or vid}]({vid}.md) — {t.get('channel', '')} — {status}")

    idx = OUT / "index.md"
    old = idx.read_text().splitlines()[2:] if idx.exists() else []
    idx.write_text("# Dissections image + son (Gemini)\n\n" + "\n".join(index + [l for l in old if not any(f"({x['id']}.md)" in l for x in targets())]) + "\n")



if __name__ == "__main__":
    main()
