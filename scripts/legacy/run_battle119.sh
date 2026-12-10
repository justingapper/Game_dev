#!/bin/bash
cd "$(dirname "$0")"
for n in simulate roster27 checkpoint47 checkpoint65; do if [[ -f "$n-v119.exit" ]] && [[ $(cat "$n-v119.exit") == 0 ]]; then continue; fi; (node "$n.mjs" > "$n-v119.txt" 2>&1; echo $? > "$n-v119.exit") & done
wait
