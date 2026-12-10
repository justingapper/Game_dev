from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([8,8,8]);let a=g.units[0],b=g.units[3];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let u of g.units)if(u!==a&&u!==b)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:4,r:6,face:3});g.first='P';g.queue=phaseQueue(g.units,'P');while(g.phase==='move')g.commitMove(g.movementOrder(g.pending(g.queue[0])[0]));Object.assign(b,{mode:'run',steps:5});fireDrafts.clear();setUnit(a);render();}''')
  assert p.locator('#fireFollowup').is_visible();assert '7.0 expected damage' in p.locator('#fireFollowup').inner_text();assert not p.locator('[data-weapon="2"]').is_checked()
  p.locator('[data-weapon="2"]').check();assert '3.5 expected damage' in p.locator('#fireFollowup').inner_text();p.locator('#resetFire').click();assert '7.0 expected damage' in p.locator('#fireFollowup').inner_text();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#confirmFire').click();assert p.evaluate('g.orders[0].ws.join()==="0,1"');assert not errors,errors
  print(f'PASS {w}x{h}: Blue joint recommendation, live follow-up preview, override/reset and declaration',flush=True);p.close()
 b.close()
