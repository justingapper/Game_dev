from pathlib import Path
from PIL import Image, ImageDraw
import json, subprocess, sys
base=Path(__file__).parent
subprocess.run([sys.executable,str(base/'build.py')],check=True)
site=base/'site';site.mkdir(exist_ok=True)
html=(base/'battletech-v128.html').read_text().replace('<style>', '<meta name="theme-color" content="#102027"><meta name="apple-mobile-web-app-capable" content="yes"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-192.png"><style>',1)
html=html.replace('</body>','''<script>if('serviceWorker' in navigator && window.isSecureContext){navigator.serviceWorker.register('./sw.js').catch(e=>console.warn('Offline install unavailable',e));}</script></body>''',1)
(site/'index.html').write_text(html)
manifest={'name':'BattleTech Tactical Command — development build','short_name':'Tactical Command','start_url':'./','scope':'./','display':'standalone','theme_color':'#102027','background_color':'#0b141a','icons':[{'src':f'icon-{n}.png','sizes':f'{n}x{n}','type':'image/png','purpose':'any'} for n in [192,512]]}
(site/'manifest.webmanifest').write_text(json.dumps(manifest,indent=2))
for n in [192,512]:
 im=Image.new('RGB',(n,n),'#102027');d=ImageDraw.Draw(im);s=n/100
 def poly(points,fill):d.polygon([(round(x*s),round(y*s)) for x,y in points],fill=fill)
 poly([(50,8),(87,29),(87,71),(50,92),(13,71),(13,29)],'#345d62');poly([(50,12),(83,31),(83,69),(50,88),(17,69),(17,31)],'#172f37')
 poly([(32,31),(40,25),(60,25),(68,31),(65,57),(35,57)],'#7edbe0');poly([(41,20),(59,20),(59,30),(41,30)],'#e4bf79');poly([(26,33),(34,33),(34,62),(24,62)],'#7edbe0');poly([(66,33),(74,33),(76,62),(66,62)],'#7edbe0');poly([(35,59),(47,59),(46,80),(33,80)],'#7edbe0');poly([(53,59),(65,59),(67,80),(54,80)],'#7edbe0');im.save(site/f'icon-{n}.png')
(site/'sw.js').write_text((base/'sw.js').read_text())
(site/'.nojekyll').touch()
