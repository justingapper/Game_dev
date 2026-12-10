from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);let a=g.units[0];Object.assign(a,{q:5,r:5,face:5});for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:5});for(let k of ['5,5','6,5','7,5','6,4','7,4'])Object.assign(g.tiles.get(k),{terrain:'clear',elevation:0});g.tiles.get('6,5').terrain='rubble';Object.assign(g.tiles.get('6,4'),{terrain:'water',elevation:-1});g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);order.select(7,5,'walk',1);render();}''')
  assert '17%' in p.locator('#movementRiskNote').inner_text();assert 'lower terrain fall risk' in p.locator('#alternateRoute').inner_text();p.locator('#alternateRoute').click();assert p.evaluate('order.preview.cost')==8;assert '8%' in p.locator('#movementRiskNote').inner_text();assert 'water entry' in p.locator('#movementRiskNote').inner_text();assert p.evaluate('order.preview.steps')==3;p.locator('#alternateRoute').click();assert '17%' in p.locator('#movementRiskNote').inner_text();p.locator('#alternateRoute').click();p.locator('#undo').click();assert p.evaluate('order.preview===null && sel.q===5 && sel.r===5');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: equal-count lower-risk route, exact forecast, reverse, undo, no overflow or JS errors',flush=True);p.close()
 b.close()
