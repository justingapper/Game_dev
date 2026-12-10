#!/bin/bash
cd "$(dirname "$0")"
for n in simulate roster27 checkpoint47 checkpoint65; do if [[ -f "$n-v122.exit" ]] && [[ $(cat "$n-v122.exit") == 0 ]]; then continue; fi; (node "$n.mjs" > "$n-v122.txt" 2>&1; echo $? > "$n-v122.exit") & done
wait
