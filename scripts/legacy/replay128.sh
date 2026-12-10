#!/bin/bash
set -u
cd "$(dirname "$0")"
run(){ local n="$1"; shift; [[ -f "$n-replay128.exit" && $(cat "$n-replay128.exit") == 0 ]] && return; "$@" > "$n-replay128.txt" 2>&1; local rc=$?; echo "$rc" > "$n-replay128.exit"; if [[ "$rc" == 0 ]]; then cmp "$n-v128.txt" "$n-replay128.txt"; fi; }
for n in simulate roster27 checkpoint47 checkpoint65 simulate_layout120 simulate_split125 simulate_split126 simulate_tactical127; do run "$n" node "$n.mjs"; done
for b in valley woodland alpine badlands snow ash scenic; do for v in ridge basin; do run "variant-$b-$v" node simulate_layout121.mjs "$b" "$v"; done; done
