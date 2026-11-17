#!/bin/sh
# usage: clone-one.sh owner/repo  (run from research/)
d="clones/$(echo "$1" | sed 's#/#__#')"
[ -d "$d" ] && exit 0
GIT_TERMINAL_PROMPT=0 git clone -q --depth 1 --filter=blob:limit=1m "https://github.com/$1.git" "$d" 2>/dev/null || echo "FAIL $1"
