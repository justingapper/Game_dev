"""Fail closed on missing/failed suites, altered build, or changed seeded outcomes."""
from pathlib import Path
import hashlib,json,re,subprocess
root=Path(__file__).parent
read=lambda name:(root/name).read_text()
expected='da567be1fe3b617aee26f227baa983e1302b1aad50db55e5f95f2f3536f3eb13'
assert hashlib.sha256((root/'battletech-v121.html').read_bytes()).hexdigest()==expected,'standalone hash'
# Independently reconstruct the exact standalone from its component source.
modules=['engine.mjs','catalog.mjs','slots.mjs','combat.mjs','physical.mjs','game.mjs','save.mjs','art.mjs','terrain-art.mjs','ui.mjs']
parts=[re.sub(r'\bexport\s+(?=(const|class|function)\b)','',re.sub(r'^import .*?;\n','',read(f),flags=re.M)) for f in modules]
assert read('ui.html').replace('/*__BUNDLE__*/','\n'.join(parts)).encode('utf-8')==(root/'battletech-v121.html').read_bytes(),'source/bundle mismatch'
for n in ('regression','simulate','roster27','checkpoint47','checkpoint65'):
 assert read(f'{n}-v121.exit').strip()=='0',n
reg=read('regression-v121.txt')
assert all(re.search(rf'^# {k} {v}$',reg,re.M) for k,v in [('tests',501),('pass',501),('fail',0),('cancelled',0),('skipped',0),('todo',0)])
scripts=re.search("scripts='([^']+)'",read('run_browser121.sh')).group(1).split()
assert all('battletech-v121.html' in read(n+'.py') for n in scripts),'wrong browser build input'
results={n:read(f'{n}-v121.exit').strip() for n in scripts}
assert len(scripts)==71 and len(set(scripts))==71 and set(results)==set(scripts) and all(n=='0' for n in results.values()),results
passes=sum(sum(line.startswith('PASS') for line in read(f'{s}-v121.txt').splitlines()) for s in scripts)
assert passes==198,passes
# Guard each script's scenario count independently, rather than only the sum.
for n in scripts:
 expected_count=4 if n in ('layout_browser120','layout_browser121') else sum(line.startswith('PASS') for line in read(f'{n}-v119.txt').splitlines())
 count=sum(line.startswith('PASS') for line in read(f'{n}-v121.txt').splitlines())
 assert expected_count>0 and count==expected_count,(n,count,expected_count)
names=('simulate','roster27','checkpoint47','checkpoint65')
for n in names:
 assert (root/f'{n}-v121.txt').read_bytes()==(root/f'{n}-v112.txt').read_bytes(),f'{n}: seeded outcome changed'
sim=[json.loads(line) for n in names for line in read(f'{n}-v121.txt').splitlines()]
assert len(sim)==9 and all(x.get('phase','over')=='over' and x['blue']*x['red']==0 for x in sim),sim
assert sum(x.get('checkpoints',0) for x in sim)==1446,sim
print(f'PASS: 501 regression cases, {len(scripts)} browser scripts / {passes} scenarios, {len(sim)} completed battles, {sum(x.get("checkpoints",0) for x in sim)} checkpoint restorations; exact standalone hash and all four baseline outcome files match')

assert read('simulate_layout120-v121.exit').strip()=='0'
layouts=[json.loads(line) for line in read('simulate_layout120-v121.txt').splitlines()]
assert {x['biome'] for x in layouts}=={'woodland','alpine','badlands','snow','ash','scenic'} and len(layouts)==6
assert all(x['phase']=='over' and x['blue']*x['red']==0 and x['checkpoints']>0 for x in layouts)
print('PASS: all six new layouts completed a seeded battle, with exact board preservation in',sum(x['checkpoints'] for x in layouts),'restorations')

subprocess.run(['node',str(root/'compare_default121.mjs')],check=True,cwd=root)
# Each newly offered variant must complete a seeded battle, not merely pass setup.
variant_results=[]
for biome in ('valley','woodland','alpine','badlands','snow','ash','scenic'):
 for variant in ('ridge','basin'):
  n=f'variant-{biome}-{variant}-v121'
  assert read(n+'.exit').strip()=='0',n
  x=json.loads(read(n+'.txt'));assert (x['biome'],x['variant'])==(biome,variant) and x['phase']=='over' and x['blue']*x['red']==0 and x['checkpoints']>0,x
  variant_results.append(x)
print('PASS: all 14 new layouts completed seeded battles with',sum(x['checkpoints'] for x in variant_results),'exact checkpoint restores')
