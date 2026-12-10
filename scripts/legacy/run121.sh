#!/bin/bash
set -eu
cd "$(dirname "$0")"
# Regenerate the optional PWA fixture from the same standalone before running tests.
python build_pwa.py
rm -f regression-v121.exit
set +e
node --test --test-concurrency=4 *.test.mjs > regression-v121.txt 2>&1
rc=$?
echo "$rc" > regression-v121.exit
exit "$rc"
