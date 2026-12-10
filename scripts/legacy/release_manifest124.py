from pathlib import Path
import hashlib,json,runpy
root=Path(__file__).resolve().parent
runpy.run_path(str(root/'verify124.py'),run_name='__main__')
files=set(['battletech-v124.html','ui.html','sw.js','release-progress-v124.json','progress-gate124-tests.txt','gate-selftest124.txt','verify124-final.txt','BattleTech-v124-verified-report.md','BattleTech-v124-verified-rules-checklist.md','BattleTech-v124-release-patch.txt'])
for pattern in ('*.mjs','*.py','*.sh','*-v124.txt','*-v124.exit','*-v112.txt','*-v121.txt','*-v123.txt','default-board120-digests.json','unchanged124.json'):
 files.update(p.name for p in root.glob(pattern) if p.is_file())
files.update(str(p.relative_to(root)) for p in (root/'site').iterdir() if p.is_file())
raw=(root/'battletech-v124.html').read_bytes()
manifest={'version':'1.24','git_blob':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),'commit':'9271418f541c8c4d3f56f5e5cfbed2318529cc26','sha256':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sorted(files)}}
(root/'release124-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Recorded',len(files),'integrity entries')
