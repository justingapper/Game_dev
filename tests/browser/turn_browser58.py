from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);let a=g.units[0];Object.assign(a,{q:5,r:5,face:0});for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});g.tiles.get('6,5').terrain='rubble';g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);order.select(7,5,'walk',0);render();}''')
  p.locator('#alternateRoute').click();assert p.evaluate('order.preview.route')=='avoid';assert p.evaluate('movementRisk(sel,order.preview,g.tiles).risk')==0;p.locator('[data-quick-turn="1"]' if w<500 else '[data-turn="1"]').click();assert p.evaluate('order.preview.route')=='avoid';assert p.evaluate('order.preview.face')!=0;assert p.evaluate('movementRisk(sel,order.preview,g.tiles).risk')==0;p.locator('#undo').click();assert p.evaluate('order.preview===null');
  p.evaluate('''()=>{sel.heat=30;order=g.movementOrder(sel);order.select(6,5,'walk',0);order.toggleDrop('walk');render();window.priorDraft=JSON.stringify(order.preview)}''');p.locator('[data-quick-turn="1"]' if w<500 else '[data-turn="1"]').click();assert p.evaluate('JSON.stringify(order.preview)===window.priorDraft');assert 'Preview unchanged' in p.locator('#moveDraftNotice').inner_text();assert p.evaluate('order.preview.drop');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: safer route retained on turn, blocked prone-drop rotation is atomic, undo, no overflow or JS errors',flush=True);p.close()
 b.close()
