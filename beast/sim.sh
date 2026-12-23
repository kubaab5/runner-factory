#!/bin/sh
npx vite build --ssr scripts/sim.ts --outDir node_modules/.sim --logLevel error >/dev/null 2>&1; timeout 110 node node_modules/.sim/sim.js "$@"
