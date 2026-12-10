"""Fail closed on missing/failed suites, altered build, or changed seeded outcomes."""
from pathlib import Path
import hashlib,json,re,subprocess
root=Path(__file__).parent
read=lambda name:(root/name).read_text()
expected='120dc96b039a2e3abc0028e26c1f8bc0750f240c6ac3f514c6bbbcd704d60328'
assert hashlib.sha256((root/'battletech-v123.html').read_bytes()).hexdigest()==expected,'standalone hash'
# Independently reconstruct the exact standalone from its component source.
modules=['engine.mjs','catalog.mjs','slots.mjs','combat.mjs','physical.mjs','game.mjs','save.mjs','art.mjs','terrain-art.mjs','ui.mjs']
parts=[re.sub(r'\bexport\s+(?=(const|class|function)\b)','',re.sub(r'^import .*?;\n','',read(f),flags=re.M)) for f in modules]
assert read('ui.html').replace('/*__BUNDLE__*/','\n'.join(parts)).encode('utf-8')==(root/'battletech-v123.html').read_bytes(),'source/bundle mismatch'
for m,digest in json.loads(read("unchanged123.json")).items():
 assert hashlib.sha256((root/m).read_bytes()).hexdigest()==digest,m
for n in ('regression','simulate','roster27','checkpoint47','checkpoint65'):
 assert read(f'{n}-v123.exit').strip()=='0',n
reg=read('regression-v123.txt')
assert all(re.search(rf'^# {k} {v}$',reg,re.M) for k,v in [('tests',542),('pass',542),('fail',0),('cancelled',0),('skipped',0),('todo',0)])
scripts=re.search("scripts='([^']+)'",read('run_browser123.sh')).group(1).split()
assert all('battletech-v123.html' in read(n+'.py') for n in scripts),'wrong browser build input'
results={n:read(f'{n}-v123.exit').strip() for n in scripts}
assert len(scripts)==73 and len(set(scripts))==73 and set(results)==set(scripts) and all(n=='0' for n in results.values()),results
passes=sum(sum(line.startswith('PASS') for line in read(f'{s}-v123.txt').splitlines()) for s in scripts)
assert passes==204,passes
# Guard each script's scenario count independently, rather than only the sum.
for n in scripts:
 expected_count=2 if n=='record_browser123' else 4 if n in ('layout_browser120','layout_browser121','mobile_browser122') else sum(line.startswith('PASS') for line in read(f'{n}-v119.txt').splitlines())
 count=sum(line.startswith('PASS') for line in read(f'{n}-v123.txt').splitlines())
 assert expected_count>0 and count==expected_count,(n,count,expected_count)
 assert not re.search(r'^(Traceback \(most recent call last\):|AssertionError:|FAIL\b)',read(f'{n}-v123.txt'),re.M),f'{n}: failure in receipt'
names=('simulate','roster27','checkpoint47','checkpoint65')
for n in names:
 assert (root/f'{n}-v123.txt').read_bytes()==(root/f'{n}-v112.txt').read_bytes(),f'{n}: seeded outcome changed'
sim=[json.loads(line) for n in names for line in read(f'{n}-v123.txt').splitlines()]
assert len(sim)==9 and all(x.get('phase','over')=='over' and x['blue']*x['red']==0 for x in sim),sim
assert sum(x.get('checkpoints',0) for x in sim)==1446,sim
print(f'PASS: 542 regression cases, {len(scripts)} browser scripts / {passes} scenarios, {len(sim)} completed battles, {sum(x.get("checkpoints",0) for x in sim)} checkpoint restorations; exact standalone hash and all four baseline outcome files match')

assert read('simulate_layout120-v123.exit').strip()=='0'
layouts=[json.loads(line) for line in read('simulate_layout120-v123.txt').splitlines()]
assert {x['biome'] for x in layouts}=={'woodland','alpine','badlands','snow','ash','scenic'} and len(layouts)==6
assert all(x['phase']=='over' and x['blue']*x['red']==0 and x['checkpoints']>0 for x in layouts)
assert (root/'simulate_layout120-v123.txt').read_bytes()==(root/'simulate_layout120-v121.txt').read_bytes(),'default biome seeded outcomes changed'
print('PASS: all six new layouts completed a seeded battle, with exact board preservation in',sum(x['checkpoints'] for x in layouts),'restorations')

subprocess.run(['node',str(root/'compare_default121.mjs')],check=True,cwd=root)
# Each newly offered variant must complete a seeded battle, not merely pass setup.
variant_results=[]
for biome in ('valley','woodland','alpine','badlands','snow','ash','scenic'):
 for variant in ('ridge','basin'):
  n=f'variant-{biome}-{variant}-v123'
  assert read(n+'.exit').strip()=='0',n
  x=json.loads(read(n+'.txt'));assert (x['biome'],x['variant'])==(biome,variant) and x['phase']=='over' and x['blue']*x['red']==0 and x['checkpoints']>0,x
  assert (root/(n+'.txt')).read_bytes()==(root/(n.replace('-v123','-v121')+'.txt')).read_bytes(),f'{n}: seeded outcome changed'
  variant_results.append(x)
print('PASS: all 14 new layouts completed seeded battles with',sum(x['checkpoints'] for x in variant_results),'exact checkpoint restores')
