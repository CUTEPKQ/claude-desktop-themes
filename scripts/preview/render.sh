#!/bin/sh
# Render a captured theme into a preview: mock app + backdrop, frame by frame, then WebP + MP4.
# Usage: scripts/preview/render.sh <capture.json> <out-base> [light|dark] [seconds] [start-seconds]
#   writes <out-base>.webp and <out-base>.mp4 (same encoder settings as make-preview.sh)
# Frames are taken by pausing every animation and seeking it, so each run gives the same frames.
# Needs ego-browser (Ego Lite), ffmpeg and img2webp.
set -eu
cap=$1; out=$2; scheme=${3:-}; secs=${4:-7}; start=${5:-20}
fps=15; w=1200; h=750
root=$(cd "$(dirname "$0")/../.." && pwd)
case "$out" in /*) ;; *) out="$PWD/$out";; esac
stage="$root/research/work/stage"; frames="$stage/frames"
rm -rf "$frames"; mkdir -p "$frames" "$(dirname "$out")"
python3 -I "$root/scripts/preview/stage.py" "$cap" "$stage/stage.html" $scheme
# The window kind the stage was built for, so SVGs that switch on prefers-color-scheme match it.
kind=$(grep -o "· [a-z]* -->" "$stage/stage.html" | tail -1 | cut -d" " -f2)

ego-browser nodejs <<JS
const task = await taskSpace("render theme preview");
const page = task.page("p1");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: $w, height: $h, deviceScaleFactor: 2, mobile: false });
await page.cdp("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "$kind" }] });
await page.goto("file://$stage/stage.html", { timeout: 30000 });
await page.waitForTimeout(800);
const n = Math.round($secs * $fps);
for (let i = 0; i < n; i++) {
  const t = ($start + i / $fps) * 1000;
  await page.evaluate((t) => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = t } }, t);
  await page.screenshot({ path: "$frames/f" + String(i).padStart(4, "0") + ".png" });
}
const animations = await page.evaluate(() => document.getAnimations().length);
// Reduced motion: reload with the system setting on and see whether two frames 1.5 s apart differ.
await page.cdp("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "$kind" }, { name: "prefers-reduced-motion", value: "reduce" }] });
await page.reload();
await page.waitForTimeout(800);
await page.screenshot({ path: "$stage/rm-a.png" });
await page.waitForTimeout(1500);
await page.screenshot({ path: "$stage/rm-b.png" });
await page.cdp("Emulation.setEmulatedMedia", { features: [] });
console.log("frames", n, "animations", animations);
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
await task.finish({ keep: [] });
JS

ffmpeg -loglevel error -y -framerate $fps -i "$frames/f%04d.png" -vf "scale=$w:-2:flags=lanczos,format=yuv420p" \
  -c:v libx264 -crf 22 -preset slow -movflags +faststart "$out.mp4"
ffmpeg -loglevel error -y -i "$frames/f%04d.png" -vf "scale=$w:-2:flags=lanczos" "$frames/s%04d.png"
img2webp -loop 0 -lossy -q 72 -m 2 -d $((1000 / fps)) "$frames"/s*.png -o "$out.webp" 2>/dev/null
# Still = under 0.1% of pixels differ by more than 8 levels (the glass blur adds a little noise).
still=$(python3 -I -c '
import sys
from PIL import Image, ImageChops
a, b = (Image.open(p).convert("L") for p in sys.argv[1:3])
d = ImageChops.difference(a, b).point(lambda v: 255 if v > 8 else 0)
moved = d.histogram()[255] / (a.width * a.height)
print("true" if moved < 0.001 else "false")' "$stage/rm-a.png" "$stage/rm-b.png")
printf '{"reducedMotionStops": %s, "webpBytes": %s}\n' "$still" "$(wc -c < "$out.webp" | tr -d ' ')" > "$out.report.json"
echo "$out.webp $(($(wc -c < "$out.webp") / 1024)) KB · $out.mp4 $(($(wc -c < "$out.mp4") / 1024)) KB · reduced motion stops: $still"
