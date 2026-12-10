from pathlib import Path
import hashlib,json,runpy
root=Path(__file__).resolve().parent
runpy.run_path(str(root/'verify121.py'),run_name='__main__')
files=set(['battletech-v121.html','ui.html','sw.js','BattleTech-v121-release-patch.txt'])
for pattern in ('*.mjs','*.py','*.sh','*-v121.txt','*-v121.exit','*-v112.txt','*-v119.txt','default-board120-digests.json'):
 files.update(p.name for p in root.glob(pattern) if p.is_file())
files.update(str(p.relative_to(root)) for p in (root/'site').iterdir() if p.is_file())
raw=(root/'battletech-v121.html').read_bytes()
manifest={'version':'1.21','git_blob':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),'sha256':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sorted(files)}}
(root/'release121-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Recorded',len(files),'integrity entries')
assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in manifest['sha256'].items())
print('PASS: all manifest entries verified')
