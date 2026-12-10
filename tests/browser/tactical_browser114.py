from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);let a=g.units[0],b=g.units[3];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let u of g.units)if(u!==a&&u!==b)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:10,r:5,face:3,mode:'run',steps:5});g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);render();}''')
  before=p.evaluate('checkpoint(g)');p.locator('#armamentQuick').click();assert p.locator('#armamentDialog').is_visible();assert 'Expected ranged damage by distance' in p.locator('#armamentBody').inner_text();assert p.locator('#armamentBody svg rect').count()==21;assert p.evaluate('Math.max(...armamentProfile(sel).map(p=>p.damage))>0');p.locator('#closeArmament').click()
  p.locator('#scoutTarget').select_option('E0');
  for overlay in ['hit','damage','incoming','net']:
   p.locator('#tacticalOverlay').select_option(overlay);assert p.locator('.tactical-cell').count()>0;assert p.evaluate('Array.from(tacticalCells().values()).every(Number.isFinite)');assert p.evaluate('checkpoint(g)')==before
  p.locator('#tacticalOverlay').select_option('damage');assert p.locator('.tactical-cell[data-mode=run]').count()>0;assert p.evaluate('tacticalCells().size===tacticalRangeEntries(order,mode).size');p.screenshot(path=f'tactical114-{w}.png');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  p.locator('#tacticalOverlay').select_option('move');assert not p.locator('.tactical-cell').count();assert p.evaluate('checkpoint(g)')==before
  # Force legal weapon declarations and confirm no playback on default resolve.
  p.evaluate('''()=>{g.phase='fire';g.queue=['P','E'];g.units[3].shutdown=true;g.commitFire(g.units[0],g.units[3],[0,1],0);g.commitFire(g.units[3],null,[],0);setUnit(g.units[0]);render();Math.random=()=>.99;}''');p.locator('#rollWeapons').click();assert p.locator('#resolveAnimated').is_visible();p.locator('#resolve').click();assert p.evaluate('!playback && g.phase!=="resolve"');assert p.locator('#replay').is_hidden();assert not errors,errors
  # Replay synthetic misses for nonlaser weapons; trajectory stays visible.
  p.evaluate('''()=>{showReplay([{a:g.units[0],b:g.units[3],v:weapons.PPC,r:2,tn:8}],()=>{});}''');p.wait_for_selector('.weapon-trajectory',timeout=2500);assert p.locator('.weapon-trajectory').count()==1;p.locator('#skipReplay').click();assert not errors,errors
  print(f'PASS {w}x{h}: armament, range chart, four overlays, unchanged checkpoint, instant damage, PPC trajectory',flush=True);p.close()
 b.close()
