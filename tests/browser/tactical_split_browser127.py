from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
fixture='''()=>{g=new Game([3,0,0]);for(let t of g.tiles.values())Object.assign(t,{terrain:'clear',elevation:0,depth:0});let [b,c,d,a,e1,e2]=g.units;for(const [u,q,r,face] of [[a,10,6,3],[b,8,4,0],[c,12,5,0],[d,25,0,0],[e1,23,7,3],[e2,22,8,3]])Object.assign(u,{q,r,face});g.first='E';g.queue=phaseQueue(g.units,'E');while(g.phase==='move')g.commitMove(g.movementOrder(g.pending(g.queue[0])[0]));fireDrafts.clear();advance(false);}'''
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click();p.evaluate(fixture)
  for target in ['P0','P1']:
   assert p.evaluate('g.losPending.b')==target;assert p.locator('#losChoicePanel').is_visible();assert p.evaluate('g.orders.length===0');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.evaluate('g=restoreCheckpoint(checkpoint(g));advance(false)');assert p.evaluate('g.losPending.b')==target
   p.locator('#losChoicePanel [data-los-choice="1"]').scroll_into_view_if_needed();p.screenshot(path=f'tactical-ai-los-{target}-{w}.png');p.locator('#losChoicePanel [data-los-choice="1"]').click()
  assert p.evaluate('g.queue[0]==="P" && g.orders[0].a.id==="E0" && new Set(Object.values(g.orders[0].targets)).size===2');assert p.evaluate('g.losChoices.length===2 && checkpoint(restoreCheckpoint(checkpoint(g)))===checkpoint(g)');p.evaluate('''()=>{while(g.phase==='fire'){let u=g.pending(g.queue[0])[0];g.commitFire(u,null,[]);}g.prepareWeaponRolls(()=>12);render();}''');assert p.locator('#weaponRollPanel [data-rolled]').count()==4;assert 'Blue 1' in p.locator('#weaponRollPanel').inner_text();assert 'Blue 2' in p.locator('#weaponRollPanel').inner_text();p.locator('#weaponRollPanel').scroll_into_view_if_needed();p.screenshot(path=f'tactical-ai-rolls-{w}.png');assert not errors,errors;print(f'PASS {w}x{h}: two defensive LOS prompts, reload, split declaration and per-target roll details',flush=True);p.close()
 b.close()
