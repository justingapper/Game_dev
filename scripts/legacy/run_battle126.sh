#!/bin/bash
cd "$(dirname "$0")"
for n in simulate roster27 checkpoint47 checkpoint65; do if [[ -f "$n-v126.exit" ]] && [[ $(cat "$n-v126.exit") == 0 ]]; then continue; fi; (node "$n.mjs" > "$n-v126.txt" 2>&1; echo $? > "$n-v126.exit") & done
wait
