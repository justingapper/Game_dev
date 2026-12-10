"""Fail closed on changed source, fixture, build or release evidence."""
from pathlib import Path
import hashlib,json,runpy
root=Path(__file__).resolve().parent
manifest=json.loads((root/'release119-manifest.json').read_text())
assert manifest['version']=='1.19'
assert manifest['git_blob']=='edcaf496c38de374323d19256a24c069caccc2a6'
for p,digest in manifest['sha256'].items():
 assert hashlib.sha256((root/p).read_bytes()).hexdigest()==digest,f'Changed release evidence: {p}'
raw=(root/'battletech-v119.html').read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==manifest['git_blob']
runpy.run_path(str(root/'verify119.py'),run_name='__main__')
print('PASS: immutable release manifest, fixture, test scripts and evidence')
