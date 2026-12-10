#!/bin/bash
cd "$(dirname "$0")"
for n in simulate roster27 checkpoint47 checkpoint65; do if [[ -f "$n-v127.exit" ]] && [[ $(cat "$n-v127.exit") == 0 ]]; then continue; fi; (node "$n.mjs" > "$n-v127.txt" 2>&1; echo $? > "$n-v127.exit") & done
wait
