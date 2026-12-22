#!/usr/bin/env bash
# Copie dans remotion/public/ les fichiers de la vidéo en cours (à lancer depuis remotion/).
# Usage : bash ../pipeline/remotion_public.sh ../videos/01-tesla
set -euo pipefail
V="$1"
cp "$V/build/timeline.json" "$V/build/narration.wav" "$V/visuals.json" "$V/thumbnail.json" "$V/metadata.json" public/
if [ -f "$V/media.json" ]; then
  cp "$V/media.json" public/
  mkdir -p public/media
  find "$V/media" -maxdepth 1 -type f -exec cp {} public/media/ \;
fi
# Format dessin animé : illustrations générées (pipeline/cartoon_assets.py).
rm -rf public/illus
if [ -d "$V/illus" ]; then
  mkdir -p public/illus
  cp "$V"/illus/*.png public/illus/
fi
rm -rf public/anim
if [ -d "$V/anim" ]; then
  mkdir -p public/anim
  cp "$V"/anim/*.mp4 public/anim/ 2>/dev/null || true
fi
# Vidéo à voir ensuite (écran de fin) : next.json et sa miniature next-thumb.png.
rm -f public/next.json public/next-thumb.png
python3 ../pipeline/next_video.py "$V" public
ls public public/media 2>/dev/null | head -50 || true
