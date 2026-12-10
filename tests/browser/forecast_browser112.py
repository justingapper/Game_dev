from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{let a=makeUnit(4,'P',0,0,0),b=makeUnit(4,'E',0,3,0),t=makeBoard();b.shutdown=true;let info=movementLOSPreview(a,b,t),rows=movementShotForecast(info,t),old=movementSalvoForecast(info,t,rows)[0];if(!old.ws.length)throw Error('empty fixture');b.shutdown=false;b.steps=10;b.mode='jump';info.from.heat=24;let plan=movementSalvoForecast(info,t,rows)[0];if(JSON.stringify(plan)!==JSON.stringify(movementSalvoForecast(info,t,[])[0])||plan.damage>=old.damage)throw Error('stale modifiers');for(let w of info.from.weap)w.broken=true;let nofire=movementSalvoForecast(info,t,rows)[0];if(nofire.ws.length||nofire.damage)throw Error('stale weapon state');if(losDetails(a,b,t).locked)throw Error('LOS locked');setUnit(g.units[0]);render();}''')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: fresh salvo legality and modifiers; no stale predictions',flush=True);p.close()
 b.close()
