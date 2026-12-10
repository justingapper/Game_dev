from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  p.evaluate('''()=>{let a=makeUnit(4,'P',0,0,0),b=makeUnit(4,'E',0,2,0),t=makeBoard(),w=a.weap[1];b.shutdown=true;let snap=prepareFireGeometry(a,b,t);if(snap.info.blocked||!aimLocations(a,b,w,t,snap).includes('CT'))throw Error('fixture not clear');b.q=3;snap=prepareFireGeometry(a,b,t);if(snap.info.blocked)throw Error('fixture not clear');t.get(key(2,0)).elevation=3;if(shotDetails(a,b,w,t,0,null,false,snap).tn!==99||aimLocations(a,b,w,t,snap).length)throw Error('stale clear shot');let k=key(b.q,b.r),tile=t.get(k);t.get(key(2,0)).elevation=0;t.delete(k);snap=prepareFireGeometry(a,b,t);t.set(k,tile);if(currentFireGeometry(a,b,t,snap)!==undefined||shotDetails(a,b,w,t,0,null,false,snap).tn>12)throw Error('restored endpoint stale');let cache=new Map();chooseFire(a,[b],t,cache);let old=[...cache.values()][0];t.get(key(2,0)).elevation=3;chooseFire(a,[b],t,cache);if([...cache.values()][0]===old||![...cache.values()][0].info.blocked)throw Error('AI cache not refreshed');setUnit(g.units[0]);render();}''')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: restored endpoint and AI cache refreshed and game rendered normally',flush=True);p.close()
 b.close()
