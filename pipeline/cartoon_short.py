"""Short vertical tiré d'une vidéo longue en dessin animé, sans rien régénérer (demande d'aurelien du 23/12/2026).

Usage : python3 pipeline/cartoon_short.py videos/<v>/shorts/<n> <video_finale.mp4>

Le Short réutilise tel quel un passage du rendu final de la vidéo longue (image, voix, musique, bruitages) :
aucune nouvelle image, aucun plan animé, aucune voix. Seul le montage vertical est nouveau :
- en haut, l'accroche (short.json "hook", mots entre *étoiles* surlignés en jaune) ;
- au milieu, le passage en 16:9 sur toute la largeur, cadre à l'encre comme les cartes du dessin animé ;
- en dessous, les sous-titres de la vidéo longue (mêmes phrases), en gros ;
- en bas, « Full video on the channel ».

<short>/short.json : {"from": "c3p2", "to": "c3p3", "hook": "Hallmark gets *50% more* TV in December",
                      "pre": 0.25, "post": 0.7}
  from / to = segments de narration (build/timeline.json de la vidéo longue), inclus.
<short>/metadata.json : comme les autres Shorts extraits (title, sentence, source, tags).
Sorties : <short>/build/short.mp4 (1080x1920, H.264, AAC, -14 LUFS), captions.srt, preview.mp4.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
INK, CREAM, PAPER, YELLOW = "#2B2118", "#FFF4DE", "#FFFBF2", "#FFC83D"
VIDEO_Y, VIDEO_H = 640, 608  # 1080 x 608 = 16:9
CAPTION_Y = VIDEO_Y + VIDEO_H + 90
MAX_SECONDS = 59.0
FONT_DIRS = ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/inter"]


def font(weight, size):
    names = {"black": ["Inter-Black.otf", "Inter-Black.ttf"], "bold": ["Inter-Bold.otf", "Inter-Bold.ttf"]}[weight]
    for d in FONT_DIRS:
        for n in names:
            if Path(d, n).exists():
                return ImageFont.truetype(str(Path(d, n)), size)
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def parse_srt(text):
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        if len(lines) < 3:
            continue
        a, b = lines[1].split(" --> ")
        sec = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + float(s[6:].replace(",", "."))  # noqa: E731
        cues.append((sec(a), sec(b), " ".join(lines[2:])))
    return cues


def wrap(draw, words, fnt, width):
    lines, cur = [], []
    for w in words:
        test = cur + [w]
        if cur and draw.textlength(" ".join(t for t, _ in test), font=fnt) > width:
            lines.append(cur)
            cur = [w]
        else:
            cur = test
    return lines + ([cur] if cur else [])


def overlay(hook, path):
    """Fond papier, accroche en haut, cadre du passage, pied de page. Le passage et les sous-titres passent par ffmpeg."""
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    for r in range(900, 0, -30):  # dégradé papier comme le dessin animé (radial, clair au centre)
        t = r / 900
        c = tuple(int(a + (b - a) * t) for a, b in zip((255, 251, 242), (255, 244, 222)))
        d.ellipse([W / 2 - r * 1.2, H * 0.45 - r * 1.4, W / 2 + r * 1.2, H * 0.45 + r * 1.4], fill=c)
    words = [(m.group(1) or m.group(2), bool(m.group(1))) for m in re.finditer(r"\*([^*]+)\*|(\S+)", hook)]
    flat = []
    for w, hi in words:
        flat += [(x, hi) for x in w.split()]
    size = 96
    while True:
        f = font("black", size)
        lines = wrap(d, flat, f, W - 140)
        if len(lines) <= 4 or size <= 60:
            break
        size -= 6
    lh = int(size * 1.18)
    y = (VIDEO_Y - 40 - lh * len(lines)) // 2 + 20
    for line in lines:
        x = (W - d.textlength(" ".join(w for w, _ in line), font=f)) / 2
        for w, hi in line:
            tw = d.textlength(w, font=f)
            if hi:
                d.rounded_rectangle([x - 10, y + size * 0.08, x + tw + 10, y + size * 1.12], 14, fill=YELLOW)
            d.text((x, y), w, font=f, fill=INK)
            x += tw + d.textlength(" ", font=f)
        y += lh
    # Cadre du passage : contour à l'encre et ombre portée, comme les cartes du dessin animé.
    d.rounded_rectangle([12, VIDEO_Y - 12 + 14, W - 12, VIDEO_Y + VIDEO_H + 12 + 14], 30, fill=INK)
    d.rounded_rectangle([12, VIDEO_Y - 12, W - 12, VIDEO_Y + VIDEO_H + 12], 30, fill=INK)
    foot = font("bold", 40)
    text = "FULL VIDEO ON THE CHANNEL"
    tw = d.textlength(text, font=foot)
    d.rounded_rectangle([(W - tw) / 2 - 34, H - 250, (W + tw) / 2 + 34, H - 170], 40, fill="#FFFFFF", outline=INK, width=6)
    d.text(((W - tw) / 2, H - 236), text, font=foot, fill=INK)
    img.save(path)


def ass(cues, path):
    """Sous-titres incrustés : gros, à l'encre, boîte blanche, centrés sous le passage."""
    fnt = "Inter Black" if any(Path(d, "Inter-Black.otf").exists() for d in FONT_DIRS) else "DejaVu Sans"
    head = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Cap,{fnt},68,&H0018212B&,&H0018212B&,&H00FFFFFF&,&H00182B2B&,-1,0,0,0,100,100,0,0,1,7,0,8,70,70,0,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    t = lambda s: f"{int(s // 3600)}:{int(s // 60 % 60):02d}:{s % 60:05.2f}"  # noqa: E731
    ev = [f"Dialogue: 0,{t(a)},{t(b)},Cap,,0,0,0,,{{\\pos(540,{CAPTION_Y})}}{txt.upper()}" for a, b, txt in cues]
    Path(path).write_text(head + "\n".join(ev) + "\n")


def main():
    short, final = Path(sys.argv[1]), Path(sys.argv[2])
    long_dir = short.parent.parent
    cfg = json.loads((short / "short.json").read_text())
    segs = {s["id"]: s for s in json.loads((long_dir / "build" / "timeline.json").read_text())["segments"]}
    t0 = max(0.0, segs[cfg["from"]]["start"] - cfg.get("pre", 0.25))
    t1 = segs[cfg["to"]]["end"] + cfg.get("post", 0.7)
    if t1 - t0 > MAX_SECONDS:
        sys.exit(f"Passage trop long : {t1 - t0:.1f} s (max {MAX_SECONDS} s) ; resserrer from/to")
    cues = [(max(a, t0) - t0, min(b, t1) - t0, txt)
            for a, b, txt in parse_srt((long_dir / "build" / "captions.srt").read_text()) if b > t0 + 0.05 and a < t1 - 0.05]
    build = short / "build"
    build.mkdir(parents=True, exist_ok=True)
    (build / "captions.srt").write_text("".join(
        f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(cues, 1)))
    dur = t1 - t0
    with tempfile.TemporaryDirectory() as tmp:
        bg, sub = Path(tmp, "bg.png"), Path(tmp, "cap.ass")
        overlay(cfg["hook"], bg)
        ass(cues, sub)
        raw = Path(tmp, "raw.mp4")
        fade = max(0.0, dur - 0.6)
        vf = (f"[1:v]scale=1080:608:flags=lanczos,setsar=1[v];[0:v][v]overlay=0:{VIDEO_Y}:shortest=1,"
              f"subtitles={sub}:fontsdir=/usr/share/fonts,fade=t=out:st={fade + 0.3:.2f}:d=0.3:color=0xFFF4DE[out]")
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "30", "-i", str(bg),
                        "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(final),
                        "-filter_complex", vf, "-map", "[out]", "-map", "1:a",
                        "-af", f"afade=t=in:d=0.15,afade=t=out:st={fade:.2f}:d=0.6",
                        "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "pcm_s16le", "-t", f"{dur:.3f}", str(raw)], check=True)
        L = "I=-14:TP=-1.5:LRA=11"
        out = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(raw), "-vn", "-af", f"loudnorm={L}:print_format=json",
                              "-f", "null", "-"], capture_output=True, text=True).stderr
        m = json.loads(out[out.rindex("{"):out.rindex("}") + 1])
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(raw), "-c:v", "copy",
                        "-af", f"loudnorm={L}:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
                               f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}",
                        "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(build / "short.mp4")], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(build / "short.mp4"), "-vf", "scale=720:1280",
                    "-c:v", "libx264", "-crf", "26", "-preset", "slow", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                    str(build / "preview.mp4")], check=True)
    music = long_dir / "build" / "music.json"  # même musique (Lyria) que la vidéo longue : mention IA dans la description
    if music.exists():
        (build / "music.json").write_text(music.read_text())
    (build / "extract.json").write_text(json.dumps({"from": cfg["from"], "to": cfg["to"], "start": round(t0, 3),
                                                    "end": round(t1, 3), "seconds": round(dur, 2)}, indent=2) + "\n")
    print(f"{short} : {dur:.1f} s ({t0:.2f} -> {t1:.2f} de la vidéo longue), {len(cues)} sous-titres")


if __name__ == "__main__":
    main()
