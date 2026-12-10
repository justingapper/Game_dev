#!/bin/bash
cd "$(dirname "$0")"
run(){ local name="$1"; shift; if [[ -f "$name.exit" ]] && [[ $(cat "$name.exit") == 0 ]];then return;fi; "$@" > "$name.txt" 2>&1; echo $? > "$name.exit"; }
run simulate_layout120-v127 node simulate_layout120.mjs &
run simulate_split125-v127 node simulate_split125.mjs &
run simulate_split126-v127 node simulate_split126.mjs &
run tactical127-replay127 node simulate_tactical127.mjs &
wait
for n in 125 126; do run split${n}-replay127 node simulate_split${n}.mjs & done
run split-visual127 python split_visual125.py &
wait
for n in 125 126; do cmp -s split${n}-replay127.txt split${n}-baseline.json; echo $? > split${n}-replay127-match.exit; done
cmp -s tactical127-replay127.txt tactical127-baseline.json; echo $? > tactical127-replay127-match.exit
