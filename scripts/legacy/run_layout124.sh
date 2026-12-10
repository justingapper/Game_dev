#!/bin/bash
cd "$(dirname "$0")"
for b in valley woodland alpine badlands snow ash scenic; do for v in ridge basin; do echo "$b $v"; done; done | xargs -P 2 -n 2 bash -c 'if [[ -f "variant-$0-$1-v124.exit" ]] && [[ $(cat "variant-$0-$1-v124.exit") == 0 ]]; then exit 0; fi; node simulate_layout121.mjs "$0" "$1" > "variant-$0-$1-v124.txt" 2>&1; echo $? > "variant-$0-$1-v124.exit"'
