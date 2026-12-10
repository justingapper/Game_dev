# BattleTech Tactical Command · v1.27 source

This snapshot rebuilds the release in `index.html` from the supplied modules. The 34 × 16 game is playable offline. Use Python 3.10+ for the standalone build. For all tests use Node 22+ and the Python packages below.

```sh
python3 run.py verify-import
python3 run.py build
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
python3 run.py unit
python3 run.py battles
python3 run.py browser
```

Open `dist/battletech-v127.html`. The runner flattens the original sibling imports inside an isolated temporary folder for each command. Edit tracked files under `src/`, `assets/`, `scripts/` and `tests/`. The original report and rules checklist are under `docs/`. Historical release tools in `scripts/legacy/` require the original, version-specific receipts. The current runner always rebuilds first and ignores old test logs.
