from pathlib import Path
import hashlib,json,runpy
root=Path(__file__).resolve().parent
runpy.run_path(str(root/'verify122.py'),run_name='__main__')
files=set(['battletech-v122.html','ui.html','sw.js','BattleTech-v122-release-patch.txt'])
for pattern in ('*.mjs','*.py','*.sh','*-v122.txt','*-v122.exit','*-v112.txt','*-v119.txt','*-v121.txt','default-board120-digests.json','unchanged122.json'):
 files.update(p.name for p in root.glob(pattern) if p.is_file())
files.update(str(p.relative_to(root)) for p in (root/'site').iterdir() if p.is_file())
files.discard('release-manifest122-v122.txt') # generated output, cannot hash while writing it
raw=(root/'battletech-v122.html').read_bytes()
manifest={'version':'1.22','git_blob':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),'sha256':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sorted(files)}}
(root/'release122-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Recorded',len(files),'integrity entries')
assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in manifest['sha256'].items())
print('PASS: all manifest entries verified')
