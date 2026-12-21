"""Veille « ce qui cartonne » (lecture seule, aucune modification de la chaîne).

Demande d'aurelien (21/12/2026) : à chaque boucle, regarder ce qui fait des millions de vues sur YouTube
et s'en inspirer. Ce script rassemble les chiffres ; la session de la boucle en tire les leçons
(pipeline/BOUCLE.md, étape « Veille »).

1. Chaînes de référence (config/veille.json) : leurs 50 dernières vidéos, vues, vues/jour et
   « multiple » = vues / médiane de la chaîne (vidéos de plus de 7 jours). Une vidéo à 2x et plus
   est un « outlier » : le sujet ou l'emballage a plu bien au-delà du public habituel.
2. Recherches YouTube (US, anglais) des vidéos les plus vues des `days` derniers jours, longues et Shorts.
3. Planches de miniatures (analytics/veille-miniatures.jpg et veille-shorts.jpg) pour les voir d'un coup.

Écrit analytics/veille.json et analytics/veille.md. Coût de quota : ~100 unités par recherche, ~1 500 en tout.
"""
import datetime as dt
import io
import json
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from upload_youtube import access_token, request  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
cfg = json.loads((ROOT / "config/veille.json").read_text())
token = access_token()
now = dt.datetime.now(dt.timezone.utc)
API = "https://www.googleapis.com/youtube/v3/"
EXCLUDED_CATEGORIES = {"10", "17", "20", "1"}  # musique, sport, jeux vidéo, films/animation
errors = []


def get(path, **params):
    try:
        with request("GET", API + path + "?" + urllib.parse.urlencode(params), token) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        errors.append(f"{path} {params.get('q') or params.get('forHandle') or ''} : {e.code} {e.read().decode()[:200]}")
        return {"items": []}


def secs(d):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


def details(ids):
    out = []
    for k in range(0, len(ids), 50):
        data = get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50]))
        for v in data.get("items", []):
            pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            age = max((now - pub).total_seconds() / 86400, 0.5)
            views = int(v.get("statistics", {}).get("viewCount", 0))
            th = v["snippet"].get("thumbnails", {})
            out.append({
                "id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
                "channel_id": v["snippet"]["channelId"], "category": v["snippet"].get("categoryId"),
                "lang": v["snippet"].get("defaultAudioLanguage") or v["snippet"].get("defaultLanguage") or "",
                "published": v["snippet"]["publishedAt"][:10], "age_days": round(age, 1),
                "duration_s": secs(v["contentDetails"].get("duration")), "views": views,
                "views_per_day": round(views / age), "likes": int(v.get("statistics", {}).get("likeCount", 0)),
                "comments": int(v.get("statistics", {}).get("commentCount", 0)),
                "thumb": (th.get("high") or th.get("medium") or th.get("default") or {}).get("url"),
            })
    return out


def is_short(v):
    return v["duration_s"] <= 180


def english(v):
    if v["lang"] and not v["lang"].startswith("en"):
        return False
    letters = [c for c in v["title"] if c.isalpha()]
    return bool(letters) and sum(c.isascii() for c in letters) / len(letters) > 0.9


# 1. Chaînes de référence
channels = []
for handle in cfg["channels"]:
    key = {"id": handle} if handle.startswith("UC") else {"forHandle": handle}
    c = get("channels", part="snippet,statistics,contentDetails", **key)
    if not c.get("items"):
        errors.append(f"chaîne introuvable : {handle}")
        continue
    c = c["items"][0]
    uploads = c["contentDetails"]["relatedPlaylists"]["uploads"]
    items = get("playlistItems", part="contentDetails", playlistId=uploads, maxResults=50).get("items", [])
    vids = details([i["contentDetails"]["videoId"] for i in items])
    for kind, sel in (("long", [v for v in vids if not is_short(v)]), ("short", [v for v in vids if is_short(v)])):
        mature = [v["views"] for v in sel if v["age_days"] >= 7]
        med = statistics.median(mature) if mature else 0
        for v in sel:
            v["kind"] = kind
            v["multiple"] = round(v["views"] / med, 2) if med else None
            v["channel_median"] = int(med)
    channels.append({"handle": handle, "title": c["snippet"]["title"], "id": c["id"],
                     "subscribers": int(c["statistics"].get("subscriberCount", 0)), "videos": vids})

# 2. Recherches : les plus vues du mois
after = (now - dt.timedelta(days=cfg["days"])).strftime("%Y-%m-%dT%H:%M:%SZ")
found = {}
for kind, queries in (("long", cfg["queries_long"]), ("short", cfg["queries_short"])):
    for q in queries:
        params = dict(part="id", type="video", order="viewCount", publishedAfter=after, regionCode=cfg["region"],
                      relevanceLanguage="en", maxResults=25, q=q)
        params["videoDuration"] = "short" if kind == "short" else "medium"
        ids = [i["id"]["videoId"] for i in get("search", **params).get("items", [])]
        if kind == "long":
            params["videoDuration"] = "long"
            ids += [i["id"]["videoId"] for i in get("search", **params).get("items", [])]
        for v in details([i for i in ids if i not in found]):
            v["kind"] = "short" if is_short(v) else "long"
            v["query"] = q
            if v["category"] not in EXCLUDED_CATEGORIES and english(v):
                found[v["id"]] = v

# Pays des chaînes trouvées : on garde le public visé (pays anglophones, ou pays non renseigné).
KEEP = {"US", "GB", "CA", "AU", "NZ", "IE"}
cids = sorted({v["channel_id"] for v in found.values()})
country = {}
for k in range(0, len(cids), 50):
    for c in get("channels", part="snippet", id=",".join(cids[k:k + 50])).get("items", []):
        country[c["id"]] = c["snippet"].get("country")
INDIA = re.compile(r"india|₹|lakh|crore|rupee|\bka\b|\bhai\b", re.I)
found = {i: v for i, v in found.items()
         if (country.get(v["channel_id"]) in KEEP or not country.get(v["channel_id"])) and not INDIA.search(v["title"])}
for v in found.values():
    v["country"] = country.get(v["channel_id"])

search_long = sorted([v for v in found.values() if v["kind"] == "long"], key=lambda v: -v["views"])[:40]
search_short = sorted([v for v in found.values() if v["kind"] == "short"], key=lambda v: -v["views"])[:30]

ref = [v for c in channels for v in c["videos"]]
recent = lambda v: v["age_days"] <= 120  # noqa: E731
outliers_long = sorted([v for v in ref if v["kind"] == "long" and recent(v) and (v["multiple"] or 0) >= 1.5],
                       key=lambda v: -(v["multiple"] or 0))[:25]
outliers_short = sorted([v for v in ref if v["kind"] == "short" and recent(v) and (v["multiple"] or 0) >= 2],
                        key=lambda v: -(v["multiple"] or 0))[:15]


# 3. Repères chiffrés sur les titres (l'interprétation revient à la boucle)
def title_traits(vs):
    if not vs:
        return {}
    n = len(vs)
    t = [v["title"] for v in vs]
    pct = lambda f: round(100 * sum(1 for x in t if f(x)) / n)  # noqa: E731
    return {
        "n": n, "longueur_moyenne": round(sum(map(len, t)) / n),
        "% avec chiffre": pct(lambda x: re.search(r"\d", x)), "% avec $": pct(lambda x: "$" in x),
        "% commence par Why/How": pct(lambda x: re.match(r"(why|how)\b", x, re.I)),
        "% question ?": pct(lambda x: "?" in x), "% vs": pct(lambda x: re.search(r"\bvs\.?\b", x, re.I)),
        "% decline/fall/collapse/dying": pct(lambda x: re.search(r"declin|fall|collaps|dying|died|bankrupt|clos", x, re.I)),
        "durée médiane (min)": round(statistics.median(v["duration_s"] for v in vs) / 60, 1),
    }


traits = {"outliers_longs": title_traits(outliers_long), "recherche_longues": title_traits(search_long),
          "recherche_shorts": title_traits(search_short)}


# 4. Planches de miniatures
def montage(vs, path, cols=4):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        errors.append("Pillow absent : pas de planche")
        return
    seen = set()
    vs = [v for v in vs if v.get("thumb") and not (v["id"] in seen or seen.add(v["id"]))][:16]
    if not vs:
        return
    W, H, T = 480, 270, 64
    rows_n = (len(vs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows_n * (H + T)), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    except OSError:
        font = ImageFont.load_default()
    for k, v in enumerate(vs):
        x, y = (k % cols) * W, (k // cols) * (H + T)
        try:
            # Seules les miniatures servies par YouTube sont téléchargées.
            if urllib.parse.urlparse(v["thumb"]).hostname != "i.ytimg.com":
                raise ValueError("miniature hors i.ytimg.com")
            with urllib.request.urlopen(v["thumb"], timeout=30) as r:
                im = Image.open(io.BytesIO(r.read())).convert("RGB")
            # Les miniatures « high » sont en 4:3 avec bandes noires : recadrer au 16:9.
            w, h = im.size
            if abs(w / h - 16 / 9) > 0.05:
                nh = int(w * 9 / 16)
                im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
            sheet.paste(im.resize((W, H)), (x, y))
        except Exception as e:  # noqa: BLE001
            errors.append(f"miniature {v['id']} : {e}")
        label = f"{k + 1}. {fmt(v['views'])} vues · {v['channel']}"[:46]
        title = v["title"] if len(v["title"]) <= 44 else v["title"][:42] + "…"
        draw.text((x + 8, y + H + 6), label, fill=(255, 200, 80), font=font)
        draw.text((x + 8, y + H + 32), title, fill=(235, 235, 235), font=font)
    sheet.save(path, quality=82)


def fmt(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(n)


montage(sorted(outliers_long, key=lambda v: -v["views"])[:8] + search_long[:8], ROOT / "analytics/veille-miniatures.jpg")
montage(search_short[:12], ROOT / "analytics/veille-shorts.jpg")

# 5. Sorties
out = {"generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "config": cfg, "traits": traits, "errors": errors,
       "outliers_long": outliers_long, "outliers_short": outliers_short,
       "search_long": search_long, "search_short": search_short,
       "channels": [{k: c[k] for k in ("handle", "title", "id", "subscribers")} for c in channels]}
(ROOT / "analytics/veille.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


def table(vs, extra):
    lines = ["| # | Titre | Chaîne | Vues | Vues/jour | Durée | Âge (j) | " + extra + " |", "|---|---|---|---|---|---|---|---|"]
    for k, v in enumerate(vs, 1):
        d = v["duration_s"]
        dur = f"{d // 60}:{d % 60:02d}"
        x = f"{v['multiple']}x" if extra == "Multiple" else v.get("query", "")
        title = v["title"].replace("|", "/")
        lines.append(f"| {k} | [{title}](https://youtu.be/{v['id']}) | {v['channel']} | {fmt(v['views'])} | "
                     f"{fmt(v['views_per_day'])} | {dur} | {v['age_days']:.0f} | {x} |")
    return "\n".join(lines)


md = [f"# Veille YouTube du {now:%d/%m/%Y}",
      "",
      "Généré par analytics/veille.py (workflow veille.yml). À lire à chaque boucle avec les planches "
      "`analytics/veille-miniatures.jpg` (longues : 8 outliers des chaînes de référence puis 8 plus vues du mois) "
      "et `analytics/veille-shorts.jpg`. On s'inspire des sujets, des angles, de la structure des titres, des "
      "miniatures et des durées ; on ne copie jamais un titre, un script, une image ou un extrait.",
      "",
      "## Repères chiffrés des titres",
      "",
      "| | " + " | ".join(traits) + " |",
      "|---|" + "---|" * len(traits)]
for key in next((t for t in traits.values() if t), {}):
    md.append(f"| {key} | " + " | ".join(str(t.get(key, "")) for t in traits.values()) + " |")
md += ["", "## Outliers longs des chaînes de référence (≥ 1,5x leur médiane, moins de 120 jours)", "",
       table(outliers_long, "Multiple"), "",
       f"## Vidéos longues les plus vues des {cfg['days']} derniers jours (recherches US)", "",
       table(search_long, "Recherche"), "",
       "## Outliers Shorts des chaînes de référence (≥ 2x)", "", table(outliers_short, "Multiple"), "",
       f"## Shorts les plus vus des {cfg['days']} derniers jours (recherches US)", "", table(search_short, "Recherche"), "",
       "## Chaînes suivies", ""]
md += [f"- {c['title']} ({c['handle']}) : {fmt(c['subscribers'])} abonnés" for c in out["channels"]]
if errors:
    md += ["", "## Erreurs", ""] + [f"- {e}" for e in errors[:30]]
(ROOT / "analytics/veille.md").write_text("\n".join(md) + "\n")
print(f"{len(channels)} chaînes, {len(outliers_long)} outliers longs, {len(search_long)} longues et "
      f"{len(search_short)} Shorts trouvés ; {len(errors)} erreurs")
for e in errors[:10]:
    print("  ", e)
