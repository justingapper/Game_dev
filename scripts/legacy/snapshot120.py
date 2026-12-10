from pathlib import Path
import hashlib,json,re,zipfile,shutil
root=Path('.'); out=Path('/mnt/data');
html=root/'battletech-v120.html'; sha=hashlib.sha256(html.read_bytes()).hexdigest()
scriptnames=re.search("scripts='([^']+)'",Path('run_browser120.sh').read_text()).group(1).split()
completed={s:Path(f'{s}-v120.exit').read_text().strip() for s in scriptnames if Path(f'{s}-v120.exit').exists()}
passed=[s for s,rc in completed.items() if rc=='0']; failed=[s for s,rc in completed.items() if rc!='0']; pending=[s for s in scriptnames if s not in completed]
scenarios=sum(sum(l.startswith('PASS') for l in Path(f'{s}-v120.txt').read_text().splitlines()) for s in passed)
newb=[json.loads(x) for x in Path('simulate_layout120-v120.txt').read_text().splitlines() if x.startswith('{')]
old=[n for n in ('simulate','roster27','checkpoint47','checkpoint65') if Path(f'{n}-v120.exit').exists() and Path(f'{n}-v120.exit').read_text().strip()=='0' and Path(f'{n}-v120.txt').read_bytes()==Path(f'{n}-v112.txt').read_bytes()]
reg=Path('regression-v120.txt').read_text();regpass=re.search(r'^# pass (\d+)$',reg,re.M); regcount=regpass.group(1) if regpass else 'incomplete'
report=f'''# BattleTech v1.20 — distinct biome geography candidate
December 9, 2026 Pacific. Recovered v1.19 verified source archive; exact candidate SHA-256 `{sha}`. Not published pending the full exact-build release gate.

## Implementation
- Added six deterministic, rotationally symmetric scenario layouts on the existing 34×16 grid. Valley retains the old map exactly; woodland has forest belts and ponds, alpine ridges and a saddle, badlands dry mesas, snow lakes and sheltered woods, ash rubble fields, and scenic rolling hills and lakes. Existing terrain classifications, elevation and standard movement/LOS code are reused; no invented snow, ice or lava modifiers. Each has clear level-zero deployment areas and a connected dry path between them, verified using adjacent elevation limits. Symmetry does not prove tactical balance.
- Setup now previews the actual rendered selected map before deployment and describes its geography. Selecting a new biome changes the next battlefield only. The in-battle appearance picker still changes palette only; cancelling setup preserves the exact active board, appearance and movement preview. Checkpoint schema unchanged; authoritative tiles remain saved and restored.
- Eight of ten bundled modules (engine, catalog, slots, combat, physical, save, art, terrain-art) byte-identical to v1.19. Only game setup/map construction and UI changed. No new rules or canonical sheet audit. Existing art still procedural 2.5D, one fixed geography per biome, no random seed/map editor; a palette can intentionally differ from geography during a battle. Actual device performance remains unverified.

## Tests
- Node regression summary: {regcount} passed; see regression-v120.txt. Eight new layout checks include exact dimensions, symmetry, no random draws, legal terrain, clear spawns, dry connectivity, initial movement options and full checkpoint round trips.
- Legacy outcome logs matching baseline: {len(old)}/4 ({', '.join(old)}). When all four match, this is nine completed seeded battles and 1,446 restores.
- New maps: {len(newb)}/6 completed seeded automated battles, {sum(b['checkpoints'] for b in newb)} round checkpoint restores with exact board retention. See simulate_layout120-v120.txt; one seed per map, not an AI benchmark.
- Exact-build completed Chromium scripts: {len(passed)}/70, {scenarios} confirmed PASS scenarios, {len(failed)} completed failures; {len(pending)} pending. Earlier four viewport smoke cases all passed before document title-only correction; final exact-build layout rerun is separately tracked. Inspected 390×844 setup screenshot; preview and Deploy fit within viewport. Other viewport screenshots retained where available.
- Strict source reconstruction passed. `verify120.py` fails closed until all 486 regressions, 70 scripts/194 browser scenarios, 9 legacy battles and 6 new-map battles, baseline comparisons and exact build hash pass. Use `./run120.sh`, `./run_battle120.sh`, `./run_browser120.sh` and `node simulate_layout120.mjs` for remaining work. A missing `.exit` is not a pass; incomplete logs do not count. Snapshot does not claim background completion.

## Open items
Complete release gate before publishing exact HTML; last published v1.19. Improve realism and geographic variety further if needed, then faction paint and selection, expanded Inner Sphere variants, Clan tech/mechs. Equal BV choice and final sprite/portrait style deferred. Prior comprehensive rules, remaining canonical sheets, native storage/physical device, AI and final art acceptance remain unverified. No private materials included.
'''
check=Path('BattleTech-v119-verified-rules-checklist.md').read_text()+f'''\n## v1.20 biome geography candidate\n- [x] Seven distinct deterministic 544-hex maps; existing terrain and elevation types only, legacy valley preserved, symmetry and dry deployment connectivity checked. Setup map preview; in-battle palette changes and cancelled setup do not change authoritative board. Existing save schema unchanged. No new tabletop rules or record sheet audit.\n- [x] Eight new layout regressions pass. Full Node summary: {regcount} passes; legacy matching logs {len(old)}/4; {len(newb)}/6 new map battles completed with {sum(b['checkpoints'] for b in newb)} round restores.\n- [~] Exact-build browser gate {len(passed)}/70 scripts, {scenarios} scenarios, {len(failed)} completed failures, {len(pending)} pending. Full verifier and logs preserved; no publication before complete verification.\n- [ ] One fixed layout per biome, procedural 2.5D art, no new rules audit, prior comprehensive fidelity/record-sheet and actual device limitations persist. Final acceptance not reached.\n'''
(out/'BattleTech-v120-report.md').write_text(report);(out/'BattleTech-v120-rules-checklist.md').write_text(check);shutil.copyfile(html,out/'BattleTech-Tactical-Command-v120.html')
Path('BattleTech-v120-report.md').write_text(report);Path('BattleTech-v120-rules-checklist.md').write_text(check)
Path('verification-progress120.json').write_text(json.dumps(dict(sha256=sha,completed=completed,pending=pending,scenarios=scenarios,newBattles=newb,baselineMatches=old),indent=2))
with zipfile.ZipFile(out/'BattleTech-v120-source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(root.rglob('*')):
  if f.is_file() and f.suffix!='.tmp' and not any(x.startswith('.') and x!='.nojekyll' for x in f.parts):z.write(f,str(f))
print(report)
