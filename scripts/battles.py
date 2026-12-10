"""Replay every v1.27 candidate receipt. This check never updates expected results."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# The harnesses run from a flat disposable copy of the source and fixtures.
ROOT = Path(__file__).resolve().parent
JOBS = {
    name: [f"{name}.mjs"]
    for name in ("simulate_layout120", "simulate", "roster27", "checkpoint47",
                 "checkpoint65", "simulate_split125", "simulate_split126",
                 "simulate_tactical127")
}
for biome in ("valley", "woodland", "alpine", "badlands", "snow", "ash", "scenic"):
    for variant in ("ridge", "basin"):
        JOBS[f"variant-{biome}-{variant}"] = ["simulate_layout121.mjs", biome, variant]


def replay(name):
    result = subprocess.run(["node", *JOBS[name]], cwd=ROOT, check=True,
                            stdout=subprocess.PIPE, text=True, timeout=900)
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    print(f"{name} finished ({len(rows)})", flush=True)
    return rows


def main():
    expected = json.loads((ROOT / "v127-battles.json").read_text())
    if expected.keys() != JOBS.keys() or sum(map(len, expected.values())) != 32:
        raise SystemExit("Incomplete v1.27 battle baseline")
    with ThreadPoolExecutor(max_workers=2) as pool:
        actual = dict(zip(JOBS, pool.map(replay, JOBS)))
    mismatches = [key for key in JOBS if actual[key] != expected[key]]
    for key in mismatches:
        print(f"{key} differs\n  expected {expected[key]}\n  received {actual[key]}")
    if mismatches:
        raise SystemExit(f"{len(mismatches)} changed battle receipts require review")
    rows = [row for group in actual.values() for row in group]
    # Roster and checkpoint harnesses assert game over internally and omit phase.
    if any(row.get("phase", "over") != "over" or (row["blue"] > 0) == (row["red"] > 0)
           for row in rows):
        raise SystemExit("Expected a decisive end to every v1.27 battle")
    restores = sum(row.get("checkpoints", 0) for row in rows)
    blue = sum(row["blue"] > 0 for row in rows)
    print(f"Matched {len(rows)} battles with {restores} restores "
          f"({blue} Blue wins, {len(rows) - blue} Red wins)")


if __name__ == "__main__":
    main()
