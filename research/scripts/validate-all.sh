#!/bin/sh
# Runs `claude plugin validate` (static, does not execute mod code) on every plugin dir under clones/.
# Output: raw/validate/<repo>__<plugin-path>.txt
mkdir -p raw/validate
find clones -path '*/.claude-plugin/plugin.json' -not -path '*/node_modules/*' | while read f; do
  dir=$(dirname "$(dirname "$f")")
  out="raw/validate/$(echo "$dir" | sed 's#^clones/##; s#/#~#g').txt"
  claude plugin validate "$dir" > "$out" 2>&1 < /dev/null
done
