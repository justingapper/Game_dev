from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{let a=makeUnit(4,'P',0,0,0),b=makeUnit(4,'E',0,3,0),t=makeBoard(),w=a.weap[1];b.shutdown=true;let snap=prepareFireGeometry(a,b,t),fake={...snap},info=movementLOSPreview(a,b,t);if(snap.info.blocked)throw Error('fixture not clear');t.get(key(2,0)).elevation=3;if(shotDetails(a,b,w,t,0,null,false,fake).tn!==99||aimLocations(a,b,w,t,fake).length)throw Error('unregistered geometry accepted');if(movementShotForecast(info,t)[0].some(r=>r.probability>0))throw Error('stale forecast');if(movementSalvoForecast(info,t)[0].damage!==0)throw Error('stale damage');setUnit(g.units[0]);render();}''')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: stale and unregistered geometry rejected; movement forecast refreshed',flush=True);p.close()
 b.close()
