from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});let a=g.units[0];Object.assign(a,{q:5,r:5,face:0});g.tiles.get('6,5').terrain='rubble';g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);order.select(7,5,'walk',0);render();}''')
  assert p.locator('#movementRiskNote').is_visible();assert p.locator('#alternateRoute').is_visible();p.locator('#alternateRoute').click();assert p.evaluate('order.preview.route')=='avoid';assert p.evaluate('order.preview.cost')==7;assert not p.locator('#movementRiskNote').count();assert 'lowest-MP' in p.locator('#alternateRoute').inner_text();p.locator('#alternateRoute').click();assert p.evaluate('order.preview.cost')==3;assert p.locator('#movementRiskNote').is_visible();p.locator('#alternateRoute').click();p.locator('#undo').click();assert p.evaluate('order.preview===null');assert p.evaluate('sel.q===5 && sel.r===5');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: alternate route and risk update, toggle back, undo, no page overflow or JS errors',flush=True);p.close()
 b.close()
