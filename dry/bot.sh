#!/bin/sh
cd "$(dirname "$0")"; export CHROME=$(find /opt/pw-browsers -name "*headless-shell" -type f | head -1); PREVIEW=1 npx vite build --logLevel error; timeout 540 node tools/bot.mjs "$@"
