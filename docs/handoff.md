# Codex handoff · 10 December 2026

## What is in Git

The [v1.27 source snapshot](https://github.com/justingapper/Game_dev/tree/e71946af9dfd1dd0acf320683a0d39ee2f3f7bab) descends from the [published commit](https://github.com/justingapper/Game_dev/commit/ed79a1b332090a7998028aa3c720e92dcabc6b21). The development branch adds the v1.28 candidate from the source archive. Root `index.html` retains Git blob `3ccdeecaf541c1319da7d07ec8f48c8e5767d18d` on both branches.

All 295 code and template files in the candidate archive are accounted for. The ten production modules, HTML template and test cases are byte-identical to their archived versions. The only edited archive script, `build_pwa.py`, launches the current Python interpreter so a virtual environment works without a separate `python` alias. The generated PWA HTML also matched. New runners isolate test outputs and compare seeded results without trusting cached exit codes. Generated bundles, old logs, screenshots, duplicate reports and private material were excluded. The original reports in `history/` describe earlier runs.

## Reproduction evidence

| Fresh local check | v1.27 | v1.28 |
| --- | ---: | ---: |
| Standalone compared with supplied HTML | Exact | Exact |
| Node regressions passed | 566 | 569 |
| Unit tests for receipt validation passed | 72 | 72 |
| Default board digests matched | 7 | 7 |
| Seeded battles matched | 32 | 32 |
| Checkpoint restores | 1,943 | 1,480 |
| Blue / Red wins | 13 / 19 | 8 / 24 |

The candidate was replayed twice from separate working copies. Counts above are per run. All 32 candidate results differ in at least one field from the released version. Seeds 113, 247, 821, 822, 825, 906, 908, 909, 910, 911 and 913 changed winner. Physical attack resolution changed the order of random draws. The fixtures are deterministic checks, with repeated configurations and no claim about AI strength. Review the changed results before accepting a release baseline. Compare `tests/baselines/v127-battles.json` with `v128-battles.json`.

### Import SHA-256 values

| Input | Digest |
| --- | --- |
| v1.27 source ZIP | `d9b66058d7cc2dbc268fa20aecdf34a12807ac57eb4e9001170df5c1d15d178b` |
| v1.27 standalone | `75b316f28ca0546e88f6038a7ff393f0c5a173cf84bce2a5da8623d1c0fc8d6f` |
| v1.28 source ZIP | `60b13d21538bd625a92e0ba3f62789180b6be0aed9f1caaae8b29ea87dccf9fd` |
| v1.28 standalone | `d560a586ead1694d25a241bb09dad92beb16f7b51e33f50b4b41b5b6378d1bfa` |

## Remaining checks

1. Run `python3 run.py browser` on a machine with Chromium. The local manifest validated 78 scripts for 216 scenarios, plus a separate two-viewport test. Chromium was unavailable locally and the Playwright browser download returned HTTP 403. No fresh local browser pass. The archived v1.28 report records 35 of 78 scripts and 83 scenarios. The v1.27 report records all 77 scripts and 214 scenarios.
2. Review changes in both battle fixtures and establish a release check for the exact candidate, including the browser results. Historical release gates refer to older versions. Check touch behavior on a physical iPhone and Safari separately.
3. Continue the [rules audit](rules-checklist.md). Indirect fire, additional physical attacks, displacement, some heat and piloting checks, water interactions and broader AI benchmarking remain open. The import did not perform a new rules or record-sheet audit. Follow [the project priorities](../AGENTS.md).
