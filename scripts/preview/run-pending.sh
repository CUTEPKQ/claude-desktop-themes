#!/bin/sh
# Generate previews for every entry with status "pending" that still has a theme without a preview.
# Keeps going when one entry fails; the log is research/work/run-pending.log.
root=$(cd "$(dirname "$0")/../.." && pwd)
log="$root/research/work/run-pending.log"; : > "$log"
for f in "$root"/themes/*/entry.json; do
  slug=$(basename "$(dirname "$f")")
  python3 -I -c 'import json,sys; e=json.load(open(sys.argv[1])); sys.exit(0 if e["status"]=="pending" and any(t.get("preview") is None for p in e["plugins"] for t in p["themes"]) else 1)' "$f" || continue
  echo "== $slug" >> "$log"
  if python3 -I "$root/scripts/preview/run.py" "$slug" >> "$log" 2>&1; then echo "ok   $slug"; else echo "FAIL $slug"; fi
done
