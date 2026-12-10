"""Create an integrity manifest only after the exact-build gate has passed."""
from pathlib import Path
import hashlib,json,re,runpy
root=Path(__file__).resolve().parent
runpy.run_path(str(root/'verify119.py'),run_name='__main__')
files=set(['battletech-v119.html','ui.html','build.py','build_pwa.py','sw.js','verify119.py','verify_release119.py','release_manifest119.py','run119.sh','run_battle119.sh','run_browser119.sh'])
files.update(p.name for p in root.glob('*.mjs'))
files.update(p.name for p in root.glob('*.py'))
files.update(p.name for p in root.glob('*-v119.txt'))
files.update(p.name for p in root.glob('*-v119.exit'))
files.update(p.name for p in root.glob('*-v112.txt'))
files.update(str(p.relative_to(root)) for p in (root/'site').iterdir() if p.is_file())
raw=(root/'battletech-v119.html').read_bytes()
manifest={'version':'1.19','git_blob':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),'sha256':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sorted(files)}}
(root/'release119-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Recorded',len(files),'integrity entries')
