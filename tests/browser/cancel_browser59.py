from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);let a=g.units[0];Object.assign(a,{q:5,r:5,face:0});for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});g.tiles.get('6,5').terrain='rubble';g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);order.select(7,5,'walk',0);render();}''')
  p.locator('#alternateRoute').click();p.evaluate('window.priorDraft=JSON.stringify(order.preview)');p.locator('#dropProne').click();assert p.evaluate('order.preview.drop');p.locator('#dropProne').click();assert p.evaluate('JSON.stringify(order.preview)===window.priorDraft');assert p.evaluate('!sel.prone');p.locator('#confirmMove').click();assert p.evaluate('g.units[0].moved && !g.units[0].prone && g.units[0].q===7 && g.units[0].r===5');assert not errors,errors
  print(f'PASS {w}x{h}: actual drop/cancel controls preserve safer route and confirmation succeeds without prone state',flush=True);p.close()
 b.close()
