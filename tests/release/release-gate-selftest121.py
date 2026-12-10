"""Regression tests for rejecting corrupt exact-build evidence, without modifying the release."""
from pathlib import Path
import subprocess,sys,json
root=Path(__file__).resolve().parent

def verify():
 return subprocess.run([sys.executable,'verify121.py'],cwd=root,capture_output=True,text=True)
def reject(name,mutate):
 p=root/name; original=p.read_bytes()
 try:
  changed=mutate(original)
  if changed is None:p.unlink()
  else:p.write_bytes(changed)
  result=verify();assert result.returncode!=0,f'accepted altered {name}'
  print('PASS rejected altered/missing',name)
 finally:p.write_bytes(original)
assert verify().returncode==0
reject('battletech-v121.html',lambda b:b+b' ')
reject('layout_browser121-v121.exit',lambda b:None)
reject('variant-alpine-ridge-v121.txt',lambda b:json.dumps(dict(json.loads(b),variant='basin')).encode())
reject('variant-valley-basin-v121.txt',lambda b:json.dumps(dict(json.loads(b),checkpoints=0)).encode())
# Preserve global count while moving a passing scenario to a different script.
a=root/'layout_browser121-v121.txt'; b=root/'browser14-v121.txt'; ao=a.read_bytes();bo=b.read_bytes()
try:
 lines=ao.splitlines(keepends=True);i=next(i for i,l in enumerate(lines) if l.startswith(b'PASS'));lost=lines.pop(i);a.write_bytes(b''.join(lines));b.write_bytes(bo+lost)
 assert verify().returncode!=0,'gate accepted shifted PASS count'
 print('PASS rejected shifted per-script scenario count')
finally:a.write_bytes(ao);b.write_bytes(bo)
assert verify().returncode==0
