from pathlib import Path
import hashlib,json,runpy
root=Path(__file__).resolve().parent
manifest=json.loads((root/'release124-manifest.json').read_text())
assert manifest['version']=='1.24'
assert manifest['git_blob']=='c7e4e30248d5128aa7734ad7d49a270d3df00fe4'
for p,digest in manifest['sha256'].items():
 assert hashlib.sha256((root/p).read_bytes()).hexdigest()==digest,f'Changed release evidence: {p}'
raw=(root/'battletech-v124.html').read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==manifest['git_blob']
runpy.run_path(str(root/'verify124.py'),run_name='__main__')
print('PASS: immutable release manifest, fixtures, scripts and evidence')
