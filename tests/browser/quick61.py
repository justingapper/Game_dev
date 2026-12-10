from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=True,has_touch=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);let a=g.units[0];Object.assign(a,{q:5,r:5,face:0});for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});g.tiles.get('6,5').terrain='rubble';g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);order.select(7,5,'walk',0);render();}''')
  control=p.locator('#quick [data-quick-id="alternateRoute"]');assert control.is_visible();assert control.inner_text()=='Safer route';control.tap();assert p.evaluate('order.preview.route===\'avoid\'');assert control.inner_text()=='Lowest MP';assert p.evaluate('movementRisk(sel,order.preview,g.tiles).risk')==0;control.tap();assert p.evaluate('!order.preview.route');p.locator('#quick [data-quick-id="undo"]').tap();assert control.count()==0;assert p.evaluate('order.preview===null');assert not errors,errors
  print(f'PASS {w}x{h}: mobile quick route toggle, return and undo',flush=True);p.close()
 b.close()
