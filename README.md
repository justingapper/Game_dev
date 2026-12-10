# BattleTech Tactical Command

**Development source · v1.28 candidate**
Use `develop` as the base for Codex work. The [release branch](https://github.com/justingapper/Game_dev/tree/main) and the root `index.html` still contain v1.27. Build the candidate from the modules to see the latest changes.

[Verified development build](https://github.com/justingapper/Game_dev/actions/runs/48667424257) · 569 Node tests · 32 seeded battles · 218 Chromium scenarios

## Build and play

From the repository root with Python 3.10 or newer, run

```sh
python3 run.py build
```

Open **`dist/battletech-v128.html`** in a browser. The standalone game has no server or package dependencies. For local HTTP testing, run `python3 -m http.server 8000 --directory dist` and open [the candidate](http://localhost:8000/battletech-v128.html).

## Set up tests

Use Node 22 or newer and a Python virtual environment. The import was tested with Node 24 and Python 3.12.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
python3 run.py unit
```

Set `CHROMIUM_PATH` to use an existing Chromium executable. On Linux, Playwright can install the system dependencies with `python3 -m playwright install --with-deps chromium`.

| Command | Purpose |
| --- | --- |
| `python3 run.py verify-import` | Check the original candidate and release hashes on this snapshot. Expected to fail after intentional source changes. |
| `python3 run.py unit physical128.test.mjs` | Run just the new deterministic dice-order tests. |
| `python3 run.py unit` | Run the Node suite, PWA checks, seven board hashes and Python receipt tests. |
| `python3 run.py battles` | Replay 32 seeded cases against the separate candidate results. |
| `python3 run.py browser --list` | Check the manifest without starting a browser. |
| `python3 run.py browser physical_order_browser128.py` | Exercise the new case at desktop and phone dimensions. |
| `python3 run.py browser` | Run the full browser suite plus the separate visual test. |
| `python3 run.py check` | Run unit, battle and browser checks against one fresh build. |
| `python3 run.py pwa` | Generate the optional installable version under `dist/site/`. |

## Source map

- `src/` contains ten game modules and the HTML template. The original vector and terrain rendering code lives in `art.mjs` and `terrain-art.mjs`.
- `assets/sw.js` provides the optional service worker. The PWA builder generates the icons.
- `tests/` contains unit tests, browser scenarios, battle harnesses, reference implementations, baselines and release checks.
- `scripts/` contains the builders and runners. `run.py` copies inputs to a fresh temporary directory so the original relative imports work. Keep filenames unique across the staged directories.
- `scripts/legacy/` and `tests/release/release-gate-selftest*.py` preserve older release tooling. Those scripts require historical build files and receipts. Use the root runner for current development.

Read [AGENTS.md](AGENTS.md) for the project priorities, [verification notes](docs/handoff.md) for the migration evidence and [the rules checklist](docs/rules-checklist.md) for the audit history.
