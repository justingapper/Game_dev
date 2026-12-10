"""Build and test a fresh snapshot. Never write to the release index."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
VERSION = (ROOT / "VERSION").read_text().strip()
if not VERSION.isdigit():
    raise SystemExit("VERSION must be a numeric build suffix")
BUNDLE = f"battletech-v{VERSION}.html"
ORIGINAL = {
    "128": "d560a586ead1694d25a241bb09dad92beb16f7b51e33f50b4b41b5b6378d1bfa",
    "127": "75b316f28ca0546e88f6038a7ff393f0c5a173cf84bce2a5da8623d1c0fc8d6f",
}
SOURCES = ("src", "assets", "scripts", "tests/unit", "tests/browser",
           "tests/battles", "tests/baselines", "tests/release")


def stage(work):
    # Keep the original sibling imports intact. Reject collisions and ignore
    # previous results, generated pages and hidden files.
    for folder in SOURCES:
        for path in (ROOT / folder).iterdir():
            if not path.is_file() or path.suffix not in {".py", ".sh", ".js", ".mjs", ".json", ".html"}:
                continue
            target = work / path.name
            if target.exists():
                raise SystemExit(f"Duplicate name in staging directory: {path.name}")
            shutil.copyfile(path, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["build", "pwa", "verify-import", "unit", "browser",
                                        "battles", "check"])
    parser.add_argument("files", nargs="*", help="Unit or browser test filenames")
    parser.add_argument("--list", action="store_true", help="Validate and list browser tests without launching")
    args = parser.parse_args()
    if args.list and args.task != "browser":
        parser.error("--list is for browser tests")
    if args.files and args.task not in ("unit", "browser"):
        parser.error("Only unit and browser take test filenames")
    if not __debug__:
        parser.error("Run without Python optimization to preserve test assertions")
    dest = ROOT / "dist"
    scratch = ROOT / ".work"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=scratch) as temp:
        work = Path(temp)
        stage(work)

        def run(*argv):
            subprocess.run(argv, cwd=work, check=True)

        def python(*argv):
            run(sys.executable, *argv)

        pwa = args.task in ("pwa", "unit", "check")
        python("build_pwa.py" if pwa else "build.py")
        artifact = work / BUNDLE
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        print(f"{BUNDLE}  SHA256 {digest}", flush=True)
        if args.task == "verify-import":
            if digest != ORIGINAL.get(VERSION):
                raise SystemExit("Generated standalone differs from the imported artifact")
            released = hashlib.sha256((ROOT / "index.html").read_bytes()).hexdigest()
            if released != ORIGINAL["127"]:
                raise SystemExit("Root release no longer matches the imported v1.27 file")
            print("Imported build and root release verified")
        if args.task in ("pwa", "build"):
            dest.mkdir(exist_ok=True)
            shutil.copyfile(artifact, dest / BUNDLE)
            if pwa:
                shutil.copytree(work / "site", dest / "site", dirs_exist_ok=True)
            print("Wrote", dest / BUNDLE)
        if args.task in ("unit", "check"):
            tests = sorted(p.name for p in work.glob("*.test.mjs"))
            if not tests or set(args.files) - set(tests):
                raise SystemExit("No unit tests found or unknown unit test filename")
            if not args.files and VERSION == "128" and len(tests) < 119:
                raise SystemExit("Incomplete v1.28 unit test suite")
            run("node", "--test", "--test-concurrency=4", *(args.files or tests))
            if not args.files:
                run("node", "compare_default121.mjs")
                python("-m", "unittest", "discover", "-s", ".", "-p", "*release_progress*test*.py")
                python("-m", "unittest", "discover", "-s", ".", "-p", "test_release_progress*.py")
        if args.task in ("battles", "check"):
            python("battles.py")
        if args.task in ("browser", "check"):
            python("browser.py", *args.files, *(["--list"] if args.list else []))
            if not args.files:
                python("browser.py", "split_visual125.py", *(["--list"] if args.list else []))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as failure:
        raise SystemExit(failure.returncode) from None
