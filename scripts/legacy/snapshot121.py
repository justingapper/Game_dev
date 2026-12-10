from pathlib import Path
import json,hashlib,re,zipfile,shutil
p=Path(__file__).parent; out=Path('/mnt/data'); read=lambda f:(p/f).read_text(); scripts=re.search("scripts='([^']+)'",read('run_browser121.sh')).group(1).split()
status=lambda n:(p/(n+'.exit')).exists() and read(n+'.exit').strip()=='0'
passed=[s for s in scripts if status(s+'-v121')]; failed=[s for s in scripts if (p/(s+'-v121.exit')).exists() and s not in passed]; scenario=sum(sum(l.startswith('PASS') for l in read(s+'-v121.txt').splitlines()) for s in passed)
variants=[f'variant-{b}-{v}-v121' for b in ('valley','woodland','alpine','badlands','snow','ash','scenic') for v in ('ridge','basin')]; vp=[n for n in variants if status(n)]; vf=[n for n in variants if (p/(n+'.exit')).exists() and n not in vp]; checks=sum(json.loads(read(n+'.txt'))['checkpoints'] for n in vp)
legacy=['simulate','roster27','checkpoint47','checkpoint65']; exact=all(status(n+'-v121') and (p/(n+'-v121.txt')).read_bytes()==(p/(n+'-v112.txt')).read_bytes() for n in legacy)
biomes=status('simulate_layout120-v121'); bc=sum(json.loads(l)['checkpoints'] for l in read('simulate_layout120-v121.txt').splitlines()) if biomes else 0
html=p/'battletech-v123.html'; sha=hashlib.sha256(html.read_bytes()).hexdigest(); assert status('regression-v121'); assert 'PASS' in read('default-board-v121.txt'); assert '501' in read('regression-v121.txt');
report=f'''# BattleTech Tactical Command v1.21 — alternate geographic layouts (candidate)
December 10, 2026. Recovered v1.20 verified source and standalone (matching SHA-256 343a14b03a14988cfdd3b718f79ff3f5acf77173f434fba8078acd4dc37ac32a). Implemented 14 additional deterministic geographic layouts, three per biome, selected in setup. Smooth symmetric coordinate warps change landform positions and proportions; two alternate valley profiles have rivers and dry crossings. All 21 layouts preview before deployment; preview and deployment use the same generator. Defaults for all seven biomes exactly match v1.20 bytes. Existing saved games retain exact board geometry; changing/cancelling setup does not modify a live battle or pending preview. No combat, catalog, critical slots, physical, save, or art module changes. In particular, mirror setup remains equal tonnage and BV; no new terrain mechanics.

## Tests captured at snapshot
- Node: 501/501 passed (15 new tests); all 21 boards distinct and deterministic, no dice consumed, valid 544 hexes, rotational symmetry, legal dry deployment and connected dry paths, initial legal moves and checkpoint round trips. Seven default board hashes verified against prior source independently.
- Legacy seeded battles/checkpoints: all 4 baseline logs byte-identical: {exact}. The four logs represent 9 completed battles and 1,446 restores if exact. Six existing non-valley layout battles all complete: {biomes}, {bc} exact round restores.
- Alternate layout seeded battles: {len(vp)}/14 completed successfully, {checks} exact round checkpoint restores. Failed: {vf or 'none observed'}. Full results pending for {14-len(vp)-len(vf)}.
- Full browser gate: {len(passed)}/71 scripts passed, {scenario} PASS scenario lines in completed scripts; failures: {failed or 'none observed'}. Remaining {71-len(passed)-len(failed)} not yet certified. Separate targeted browser run logged all four viewport scenarios (1440×900, 390×844, 320×740, 844×390), including 21 previews, alternate deployment, cancellation, and no page errors; direct run did not capture an exit marker, so rerun in the full gate. Desktop and mobile setup screenshots inspected; usable at 390px with vertical scrolling.
- Standalone SHA-256 `{sha}`. Do not publish until `verify121.py` succeeds. Current release remains v1.20. No GitHub writes or live-site checks attempted this run.

## Resume
Extract source archive to an empty directory. `bash run121.sh` runs regression and rebuilds optional PWA; `bash run_battle121.sh` resumes legacy tests, `bash run_browser121.sh` resumes incomplete browser scripts, `bash run_layout121.sh` resumes alternate battles. If needed, `node simulate_layout120.mjs > simulate_layout120-v121.txt 2>&1; echo $? > simulate_layout120-v121.exit`. Run `python verify121.py` after all suites; it requires exact SHA, component reconstruction, 501 Node tests, 71 browser scripts/198 scenarios with individual counts, 9 exact baseline games, six default-biome games and 14 alternate games. Re-run a failing test after debugging and regenerate evidence for any changed standalone. Use fresh main/index.html blob SHA before publishing exact tested bytes. The PWA remains optional; its service worker cache ID remains v120 and is not part of the published standalone.

## Limitations / next
Procedural 2.5D, fixed presets rather than unlimited generation, still not photographic terrain. No new authoritative rules or record-sheet audit performed; all prior gaps remain. Actual physical mobile devices, AI benchmarking and independent live deployment check still outstanding. Terrain visual realism remains priority, then faction selection/paint, Inner Sphere variants and Clan tech/mechs. Equal BV decision and final mech art remain deferred. No private reference PDFs included. Final acceptance not reached.
'''
(out/'BattleTech-v121-report.md').write_text(report); shutil.copyfile(html,out/'BattleTech-Tactical-Command-v121.html'); previous=Path('/mnt/data/BattleTech-v120-verified-rules-checklist.md').read_text(); (out/'BattleTech-v121-rules-checklist.md').write_text(previous+f'\n\n## v1.21 — alternate layout update\nScenario geometry only. No rule or canonical record changes. All prior verification gaps remain. 501 regression tests passed; seven default map hashes equal v1.20; 14 additional legal symmetric 544-hex maps tested, {len(vp)} completed seeded variant battles and {len(passed)} full-gate browser scripts verified as of this snapshot. Terrain coverage remains visual guidance, never a mechanical classification rule. Release gate incomplete.\n')
progress={'sha256':sha,'regression':501,'completed_browser_scripts':passed,'failed_browser_scripts':failed,'completed_variants':vp,'failed_variants':vf,'legacy_exact':exact,'existing_biomes_complete':biomes}; (p/'verification-progress121.json').write_text(json.dumps(progress,indent=2))
# Preserve source, fixtures, test runners, baseline evidence, and only completed current evidence. No private reference files.
with zipfile.ZipFile(out/'BattleTech-v121-source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 files=set([html,p/'battletech-v120.html',p/'ui.html',p/'sw.js',p/'default-board120-digests.json',p/'verification-progress121.json',p/'layout121-targeted-observed.txt',p/'default-board-v121.txt'])
 for glob in ('*.mjs','*.py','*.sh','*-v112.txt','*-v119.txt','*-v120.txt','*-v120.exit','layout121-*.png','BattleTech-v120-verified-*.md'):
  files.update(p.glob(glob))
 for f in p.glob('*-v121.exit'):
  files.add(f); log=f.with_suffix('.txt');
  if log.exists():files.add(log)
 files.update(f for f in (p/'site').iterdir() if f.is_file())
 for f in sorted(files):
  if f.is_file():z.write(f,f.relative_to(p))
 for name in ('BattleTech-v121-report.md','BattleTech-v121-rules-checklist.md'):z.write(out/name,name)
print(report)
