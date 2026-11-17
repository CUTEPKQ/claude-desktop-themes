#!/bin/sh
# Turn a screen recording into a gallery preview:
#   <out>.webp  animated WebP for the README (15 fps, 1200 px wide, loops)
#   <out>.mp4   H.264 source for the website
# Usage: scripts/make-preview.sh recording.mov docs/previews/<slug>/<id> [start-seconds] [length-seconds]
# Needs ffmpeg and img2webp (brew install ffmpeg webp).
set -eu
in=$1; out=$2; start=${3:-0}; len=${4:-7}
fps=15; width=1200
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$(dirname "$out")"

ffmpeg -loglevel error -y -ss "$start" -t "$len" -i "$in" -an \
  -vf "fps=30,scale=${width}:-2:flags=lanczos,format=yuv420p" \
  -c:v libx264 -crf 22 -preset slow -movflags +faststart "$out.mp4"

ffmpeg -loglevel error -y -i "$out.mp4" -vf "fps=$fps" "$tmp/f%04d.png"
img2webp -loop 0 -lossy -q 72 -m 2 -d $((1000 / fps)) "$tmp"/f*.png -o "$out.webp" >/dev/null

size=$(wc -c < "$out.webp")
echo "$out.webp $((size / 1024)) KB · $out.mp4 $(($(wc -c < "$out.mp4") / 1024)) KB"
[ "$size" -le 4194304 ] || echo "warning: WebP is over 4 MB; shorten the clip or lower -q" >&2
