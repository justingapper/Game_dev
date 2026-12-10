"""Prove gate rejects a modified build, missing test receipt, and a missing individual PASS."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
def reject(name, mutate):
 p=root/name; original=p.read_bytes()
 try:
  changed=mutate(original)
  if changed is None: p.unlink()
  else: p.write_bytes(changed)
  result=subprocess.run([sys.executable,'verify120.py'],cwd=root,capture_output=True,text=True)
  assert result.returncode!=0, f'gate accepted altered {name}'
  print('PASS rejected altered/missing',name)
 finally: p.write_bytes(original)
subprocess.run([sys.executable,'verify120.py'],cwd=root,check=True)
reject('battletech-v120.html',lambda b:b+b' ')
reject('layout_browser120-v120.exit',lambda b:None)
# Remove a PASS from one script and add it to a different script, preserving the total.
a=root/'layout_browser120-v120.txt'; b=root/'browser14-v120.txt'; ao=a.read_bytes();bo=b.read_bytes()
try:
 lines=ao.splitlines(keepends=True); i=next(i for i,l in enumerate(lines) if l.startswith(b'PASS'))
 lost=lines.pop(i);a.write_bytes(b''.join(lines));b.write_bytes(bo+lost)
 result=subprocess.run([sys.executable,'verify120.py'],cwd=root,capture_output=True,text=True)
 assert result.returncode!=0,'gate accepted shifted PASS count'
 print('PASS rejected shifted per-script scenario count')
finally: a.write_bytes(ao);b.write_bytes(bo)
subprocess.run([sys.executable,'verify120.py'],cwd=root,check=True)
