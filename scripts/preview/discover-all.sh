#!/bin/sh
# Run discovery on every plugin in the given repos (one owner/name per line on stdin), from research/clones/.
# Writes research/work/discover/<owner__repo>~<plugin-path>.json
root=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$root/research/work/discover"
while read repo; do
  d="$root/research/clones/$(echo "$repo" | sed 's#/#__#')"
  find "$d" -path '*/.claude-plugin/plugin.json' -not -path '*/node_modules/*' | while read f; do
    pdir=$(dirname "$(dirname "$f")")
    rel=${pdir#$d}; rel=${rel#/}
    name=$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "$f")
    out="$root/research/work/discover/$(echo "$repo" | sed 's#/#__#')~$(echo "${rel:-.}" | tr / "~").json"
    [ -f "$out" ] && continue
    python3 -I "$root/scripts/preview/kit.py" discover "$pdir" "$name" "$out" > /dev/null 2>"$out.err" && rm -f "$out.err" || echo "FAIL $repo $rel"
  done
done
