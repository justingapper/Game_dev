"""Run staged Playwright scenarios in isolated Python processes, ignoring saved results."""
import argparse
import concurrent.futures
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


# Per-file scenario counts from the verified v1.27 records and v1.28 addition.
TWO = set("""
browser14 outcome_browser49 activation_browser50 integrity_browser51 records_browser54
route_browser55 route_browser56 route_browser57 turn_browser58 cancel_browser59
reserve_browser60 quick61 fired_browser62 heat_browser63 phase_browser64 phase_browser65
phase_browser66 phase_browser67 terminal_browser68 heat_life_browser69 heat_phase_browser70
heat_quick_browser71 record_browser123 split_browser124 split_browser125 tactical_split_browser127
physical_order_browser128 split_visual125
""".split())
FOUR = set("""
roster_browser53 log_browser99 log_browser100 visual_browser115 terrain_art_browser118
layout_browser120 layout_browser121 mobile_browser122 split_browser126
""".split())


def find_chromium():
    from playwright.sync_api import Error, sync_playwright
    override = os.getenv("CHROMIUM_PATH")
    candidates = [override] if override else [None] + [
        path for name in ("chromium", "chromium-browser", "google-chrome")
        if (path := shutil.which(name))
    ]
    failures = []
    with sync_playwright() as pw:
        for candidate in candidates:
            try:
                browser = pw.chromium.launch(executable_path=candidate, timeout=10000)
                print("Chromium", browser.version, candidate or "(Playwright)", flush=True)
                browser.close()
                return candidate
            except Error as error:
                failures.append(f"{candidate or 'Playwright'}: {str(error).splitlines()[0]}")
    raise SystemExit("\n".join(failures) +
                     "\nInstall with python3 -m playwright install chromium or set CHROMIUM_PATH.")


def run(script, executable):
    # The original cases use /usr/bin/chromium. Change only that path in a
    # scratch sibling so __file__ still resolves the same standalone build.
    source = script.read_text(encoding="utf-8")
    source = source.replace("executable_path='/usr/bin/chromium'", f"executable_path={executable!r}")
    with tempfile.NamedTemporaryFile(dir=".", suffix=".py", delete=False) as f:
        f.write(source.encode("utf-8"))
    log = script.with_suffix(".log")
    try:
        with log.open("wb") as output:
            try:
                status = subprocess.run([sys.executable, "-E", "-X", "utf8", "-u", f.name],
                                        stdout=output, stderr=subprocess.STDOUT, timeout=180).returncode
            except subprocess.TimeoutExpired:
                status = 124
                output.write(b"\nTimed out after 180 seconds\n")
    finally:
        Path(f.name).unlink()
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    passed = sum(line.startswith("PASS ") for line in lines)
    expected = 2 if script.stem in TWO else 4 if script.stem in FOUR else 3
    if status or passed != expected:
        print(f"FAIL {script} (exit {status}, {passed}/{expected} scenarios)\n" + "\n".join(lines[-15:]), flush=True)
        return 0
    print(f"PASS {script} ({passed} scenarios)", flush=True)
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", nargs="*", help="optional staged filenames, e.g. browser14.py")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    # Use only the script list, never the old shell runner's receipt cache.
    version = re.search(r"battletech-v(\d+)\.html", Path("build.py").read_text()).group(1)
    manifest = Path(f"run_browser{version}.sh").read_text()
    suite = [s + ".py" for s in re.search(r"^scripts='([^']+)'", manifest, re.M).group(1).split()]
    available = {name: Path(name) for name in suite + ["split_visual125.py"]}
    if len(suite) != {"127": 77, "128": 78}.get(version, len(suite)) or len(available) != len(suite) + 1:
        parser.error("Invalid browser suite manifest")
    names = args.scripts or suite
    if not names or len(set(names)) != len(names) or args.jobs < 1 or set(names) - available.keys():
        parser.error("Check the staged filenames and worker count. Use --list to see available cases.")
    for name in names:
        path = available[name]
        if not path.is_file() or f"battletech-v{version}.html" not in path.read_text(encoding="utf-8"):
            parser.error(f"Missing or stale browser test {name}")
    if args.list:
        print(*names, sep="\n")
        return
    executable = find_chromium()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        counts = list(pool.map(lambda name: run(available[name], executable), names))
    print(f"{sum(bool(n) for n in counts)}/{len(names)} browser scripts, {sum(counts)} passing scenarios")
    if not all(counts):
        sys.exit(1)


if __name__ == "__main__":
    main()
