# Changelog

## v1.28 candidate

- The recovered candidate resolves physical hit locations and damage in order after rolling all declared attacks. Three typed-dice regressions and a desktop/mobile scenario cover the change.
- Imported the modular source into Git, with isolated build and test commands and separate v1.27 and v1.28 replay fixtures. The migration preserves the game code and standalone bytes.
- See [verification and remaining work](docs/handoff.md) and [the original candidate report](docs/history/BattleTech-v128-report.md).

## v1.27 release

- Added AI split-fire declarations, defender line-of-sight choices and checkpoint coverage. See [the original report](docs/history/BattleTech-v127-verified-report.md).
- [Release commit](https://github.com/justingapper/Game_dev/commit/ed79a1b332090a7998028aa3c720e92dcabc6b21) · [restored modular source](https://github.com/justingapper/Game_dev/tree/e71946af9dfd1dd0acf320683a0d39ee2f3f7bab).
