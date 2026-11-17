#!/bin/sh
# Capture what a theme mod draws, without the app: its Backdrop SVG and the theme.set call.
# Usage: scripts/preview/capture.sh <plugin-dir> <plugin-name> <scene-id> "<command args>" <out.json>
# See kit.py for how the mod is run (Claude Code's test kit, everything stubbed).
exec python3 -I "$(dirname "$0")/kit.py" capture "$@"
