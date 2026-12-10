from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);g.first='P';g.queue=phaseQueue(g.units,'P');for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});let a=g.units[0];Object.assign(a,{q:4,r:4,face:0,gyroHits:1});setUnit(a);mode='run';order.select(7,4,'run',0);render();}''')
  assert 'damaged gyro run' in p.locator('#movementRiskNote').inner_text();p.locator('#dropProne').click();assert p.locator('#movementRiskNote').count()==0;assert p.evaluate('order.preview.drop && !sel.prone');p.locator('#dropProne').click();assert 'damaged gyro run' in p.locator('#movementRiskNote').inner_text();p.locator('#dropProne').click();p.locator('#confirmMove').click();assert p.evaluate('g.units[0].moved && g.units[0].prone && g.units[0].q===7 && g.units[0].steps===3');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: reversible drop removes end check, confirmation preserves movement',flush=True);p.close()
 b.close()
