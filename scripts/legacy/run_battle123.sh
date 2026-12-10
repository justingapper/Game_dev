#!/bin/bash
cd "$(dirname "$0")"
for n in simulate roster27 checkpoint47 checkpoint65; do if [[ -f "$n-v123.exit" ]] && [[ $(cat "$n-v123.exit") == 0 ]]; then continue; fi; (node "$n.mjs" > "$n-v123.txt" 2>&1; echo $? > "$n-v123.exit") & done
wait
