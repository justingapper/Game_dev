#!/bin/bash
cd "$(dirname "$0")"
for n in simulate roster27 checkpoint47 checkpoint65; do if [[ -f "$n-v124.exit" ]] && [[ $(cat "$n-v124.exit") == 0 ]]; then continue; fi; (node "$n.mjs" > "$n-v124.txt" 2>&1; echo $? > "$n-v124.exit") & done
wait
