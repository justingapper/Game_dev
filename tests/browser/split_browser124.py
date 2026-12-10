from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);let [a,,,b,c]=g.units;for(let t of g.tiles.values())Object.assign(t,{terrain:'clear',elevation:0,depth:0});for(let u of g.units)if(![a,b,c].includes(u))u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:7,r:5,face:3});Object.assign(c,{q:4,r:7,face:3});g.first='P';g.queue=phaseQueue(g.units,'P');while(g.phase==='move')g.commitMove(g.movementOrder(g.pending(g.queue[0])[0]));fireDrafts.clear();setUnit(a);target=b;tw=0;chosen=new Set([0,2]);aims={};ammoChoices={};render();}''')
  panel=p.locator('#splitFirePreview');assert panel.is_visible();before=p.evaluate('JSON.stringify([g.units,g.orders,[...chosen],target.id])');panel.locator('summary').click();assert 'modifier +2' in panel.inner_text();assert 'Preview is reversible' in panel.inner_text();assert p.evaluate('JSON.stringify([g.units,g.orders,[...chosen],target.id])')==before;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#confirmFire').click();assert p.evaluate('g.orders[0].ws.join()==="0,2" && g.orders[0].b.id==="E0"');assert not errors,errors
  print(f'PASS {w}x{h}: read-only split-fire preview, unchanged draft and ordinary declaration',flush=True);p.close()
 b.close()
