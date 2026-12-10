"""Negative release tests; restore exact artifacts even if an assertion fails."""
from pathlib import Path
import subprocess,sys,json
root=Path(__file__).resolve().parent

def verify():
    return subprocess.run([sys.executable,'verify126.py'],cwd=root,capture_output=True,text=True)
def reject(name,mutate):
    p=root/name; original=p.read_bytes()
    try:
        changed=mutate(original)
        if changed is None:p.unlink()
        else:p.write_bytes(changed)
        result=verify();assert result.returncode!=0,f'accepted altered {name}'
        print('PASS rejected altered/missing',name,flush=True)
    finally:p.write_bytes(original)
first=verify();assert first.returncode==0,first.stderr
reject('battletech-v126.html',lambda b:b+b' ')
reject('split_browser126-v126.exit',lambda b:None)
reject('split_browser126-v126.txt',lambda b:b+b'FAIL browser error\n')
reject('split_browser126-v126.txt',lambda b:b.splitlines(keepends=True)[0])
reject('variant-alpine-ridge-v126.txt',lambda b:json.dumps(dict(json.loads(b),variant='basin')).encode())
for k,v in [('seed',124),('round',8),('red',1),('shots',105),('checkpoints',89),('splitShots',1)]:
    reject('simulate_split125-v126.txt',lambda b:json.dumps(dict(json.loads(b),**{k:v})).encode())
reject('split126-replay126.exit',lambda b:None)
reject('split126-replay126.txt',lambda b:json.dumps(dict(json.loads(b),shots=98)).encode())
reject('simulate_split126-v126.txt',lambda b:json.dumps(dict(json.loads(b),splitShots=2)).encode())
reject('regression-fresh126.txt',lambda b:b.replace(b'# fail 0',b'# fail 1'))
assert verify().returncode==0
