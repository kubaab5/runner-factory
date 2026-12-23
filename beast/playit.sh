#!/bin/sh
# playit.sh <name> <w> <h> <touch> [hash] [lang]
export CHROME=$(find /opt/pw-browsers/chromium_headless_shell-1243 -name "*headless-shell" -type f | head -1)
cd "$(dirname "$0")"; mkdir -p /tmp/s; rm -f /tmp/s/$1-*.png
timeout 170 node scripts/play.mjs dist-preview /tmp/s/$1 $2 $3 $4 "$5" "${6:-ru}"
cd /tmp/s && montage $(ls -tr $1-*.png | head -10) -tile $([ $2 -lt $3 ] && echo 5x2 || echo 3x) -geometry $([ $2 -lt $3 ] && echo 390x || echo 640x)+4+4 $1.png
