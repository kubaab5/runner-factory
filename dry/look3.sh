#!/bin/sh
W=${W:-960} H=${H:-540} ./shot.sh "$@" 2>&1 | grep -v useProgram | cut -c1-1500 | head -40
