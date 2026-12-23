#!/bin/sh
export CHROME=$(find /opt/pw-browsers/chromium_headless_shell-1243 -name "*headless-shell" -type f)
cd "$(dirname "$0")"; mkdir -p promo
for c in "$@"; do node scripts/film.mjs $c && python3 scripts/mix.py $c promo/Scrawly_$c.mp4; done
