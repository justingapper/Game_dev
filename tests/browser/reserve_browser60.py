from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);let a=g.units[0];Object.assign(a,{q:5,r:5,face:0});for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:h.q>=3&&h.q<=9&&h.r>=3&&h.r<=8?0:5});for(let [q,r,terrain] of [[4,3,'woods'],[7,3,'water'],[3,4,'rubble'],[5,4,'water'],[7,4,'woods'],[8,4,'rubble'],[7,5,'rubble'],[4,6,'rubble'],[5,6,'water'],[6,6,'rubble'],[7,6,'rubble'],[8,6,'woods'],[9,6,'rubble'],[6,7,'water'],[8,7,'woods'],[9,7,'water'],[3,8,'water'],[5,8,'water'],[7,8,'rubble']])Object.assign(g.tiles.get(`${q},${r}`),{terrain,elevation:terrain==='water'?-1:0});g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);order.select(4,7,'walk',2);render();}''')
  p.locator('#dropProne').click();p.locator('#alternateRoute').click();assert p.evaluate("order.preview.route==='avoid-reserved' && order.preview.drop && order.preview.cost===8");assert 'lowest-MP' in p.locator('#alternateRoute').inner_text();p.locator('#dropProne').click();assert p.evaluate('order.preview.cost===7 && !order.preview.drop');p.evaluate('Math.random=()=>0.9');p.locator('#confirmMove').click();assert p.evaluate('g.units[0].moved && !g.units[0].prone && g.units[0].q===4 && g.units[0].r===7');assert not errors,errors
  print(f'PASS {w}x{h}: reserved safer route available, label correct, cancel and commit succeed',flush=True);p.close()
 b.close()
