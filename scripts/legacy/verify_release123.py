from pathlib import Path
import hashlib,json,runpy
root=Path(__file__).resolve().parent
manifest=json.loads((root/'release123-manifest.json').read_text())
assert manifest['version']=='1.23'
assert manifest['git_blob']=='e27ce4dec79cf65c0bf39c533337c248aefa0630'
for p,digest in manifest['sha256'].items():
 assert hashlib.sha256((root/p).read_bytes()).hexdigest()==digest,f'Changed release evidence: {p}'
raw=(root/'battletech-v123.html').read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==manifest['git_blob']
runpy.run_path(str(root/'verify123.py'),run_name='__main__')
print('PASS: immutable release manifest, fixtures, scripts and evidence')
