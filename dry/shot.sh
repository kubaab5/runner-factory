#!/bin/sh
cd "$(dirname "$0")"; export CHROME=$(find /opt/pw-browsers -name "*headless-shell" -type f | head -1); rm -f /tmp/d/*.jpg; PREVIEW=1 npx vite build --logLevel error; timeout 170 node tools/look.mjs "$@"; cd /tmp/d && montage $(ls -tr *.jpg) -tile 2x -geometry 960x+3+3 m.jpg
