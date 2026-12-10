from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([0,0,0]);let [a,p1,p2,b,c,e2]=g.units;for(let t of g.tiles.values())Object.assign(t,{terrain:'clear',elevation:0,depth:0});for(let [u,q,r,face] of [[a,5,5,0],[p1,2,3,0],[p2,2,5,0],[b,7,5,3],[c,4,7,3],[e2,10,7,3]])Object.assign(u,{q,r,face});g.first='P';g.queue=phaseQueue(g.units,'P');while(g.phase==='move')g.commitMove(g.movementOrder(g.pending(g.queue[0])[0]));fireDrafts.clear();setUnit(a);target=b;tw=0;chosen=new Set([0,2]);aims={};ammoChoices={};render();}''')
  panel=p.locator('#splitFirePreview');assert panel.is_visible();before=p.evaluate('checkpoint(g)');panel.locator('summary').click();assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');btn=panel.locator('[data-split-target="E1"][data-split-weapon="0"][data-split-primary="E0"]');assert btn.count()==1;p.screenshot(path=f'split-preview-{w}.png');btn.click();assert p.evaluate('g.orders[0].targets[0].id==="E1" && g.orders[0].targets[2].id==="E0"');assert p.evaluate('checkpoint(restoreCheckpoint(checkpoint(g)))===checkpoint(g)');p.evaluate('''()=>{while(g.phase==='fire'){let u=g.pending(g.queue[0])[0];g.commitFire(u,null,[]);}g.prepareWeaponRolls(()=>12);render();}''');assert p.evaluate('g.pendingWeaponAttacks().filter(x=>x.a.id==="P0").map(x=>x.b.id).join()==="E1,E0"');assert p.evaluate('checkpoint(restoreCheckpoint(checkpoint(g)))===checkpoint(g)');p.screenshot(path=f'split-rolls-{w}.png');assert not errors,errors
  print(f'PASS {w}x{h}: reversible preview, actual split declaration, separate attack targets, checkpoint and roll replay',flush=True);p.close()
 b.close()
