# Working on Tactical Command

## Start here

- Start feature branches from `develop`, for example `feature/terrain-shorelines`. Keep `main` as the release target. Root `index.html` is the published v1.27 snapshot. Development files live under `src/`.
- Read [the current handoff](docs/handoff.md) and the latest entries in [the rules checklist](docs/rules-checklist.md). Historical notes describe the build at the time of writing.
- Reproduce the candidate with `python3 run.py build`. Run `python3 run.py unit`, then `python3 run.py battles` and `python3 run.py browser`. See [README](README.md) for the environment. A successful manifest check alone does not exercise a browser.
- The bundle builder strips single-line imports and joins modules in an explicit order. Keep the exported module API and the inline bundle consistent. Add tests for source behavior and the actual standalone page.
- Keep previous battle results for comparison. Review changes in dice consumption and outcomes before updating any expected results. A replay match demonstrates reproducibility only.

## Current engineering priorities

1. Fix engine errors before visual work. The v1.28 Chromium suite passed on GitHub. Review physical attack sequencing and the changed outcomes before release. All declared physical attacks roll to hit before damage. Resolve each successful hit's location and effects before rolling the next location. A previously declared reciprocal attack survives loss of the attacking limb.
2. Preserve 3–5 units per side, equal tonnage, the 34 × 16 board, reversible orders and the existing movement forecasts. Verify official rules, errata and record sheets when changing mechanics. Record page references, tests and uncertainties. Keep private manuals, scans, extracted text, reference artwork and credentials outside Git.
3. Refine continuous terrain first. Keep overhead and oblique views, natural boundaries and readable overlays. Aim for one terrain type visually occupying roughly 70–80% of a boundary hex. The board data determines gameplay. Rendering and previews must consume no game dice.
4. Next come independent faction and paint choices, additional Inner Sphere variants including the Atlas, then Clan machines such as the Timber Wolf and Mad Dog. Verify technology and sheets before implementation. The user has left BV balancing and the final sprite and portrait styles undecided.

## Release discipline

Capture new reproducible tests, completed battle outcomes, browser results and any limits. Keep the checklist and changelog current. For an authorized release, read the existing `main/index.html` blob SHA immediately before updating, protect against concurrent edits, and publish only the exact tested standalone bytes. Check the pinned commit, the branch blob and the deployed page separately. Preserve all unrelated files. Keep an incomplete candidate on `develop`.
