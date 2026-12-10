"""Fail closed on changed source, fixture, build or release evidence."""
from pathlib import Path
import hashlib,json,runpy
root=Path(__file__).resolve().parent
manifest=json.loads((root/'release120-manifest.json').read_text())
assert manifest['version']=='1.20'
assert manifest['git_blob']=='d5d33a4ac38df941c92cf5fcdfba81e038e31964'
for p,digest in manifest['sha256'].items():
 assert hashlib.sha256((root/p).read_bytes()).hexdigest()==digest,f'Changed release evidence: {p}'
raw=(root/'battletech-v120.html').read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==manifest['git_blob']
runpy.run_path(str(root/'verify120.py'),run_name='__main__')
print('PASS: immutable release manifest, fixture, test scripts and evidence')
