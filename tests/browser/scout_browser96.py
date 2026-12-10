from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([8,8,8]);let a=g.units[0],b=g.units[3];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let u of g.units)if(u!==a&&u!==b)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:4,r:6,face:3,mode:'run',steps:5});g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);render();}''')
  before=p.evaluate('checkpoint(g)');p.locator('#scoutTarget').select_option('E0');assert '7.0 expected physical follow-up damage' in p.locator('.scout-melee').inner_text();assert 'AC/5' not in p.locator('.scout-salvo').first.inner_text();assert p.locator('.scout-threat .scout-melee').count()==0
  assert p.evaluate('''()=>{let c=[...order.ranges.walk.values()].flat().find(p=>p.q===7&&p.r===5);if(!c||!order.select(c.q,c.r,'walk',c.face))return false;render();return true;}''');assert p.locator('.scout-melee').count()==0;p.locator('#undo').click();assert '7.0 expected physical follow-up damage' in p.locator('.scout-melee').inner_text();assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: joint movement scout, arm reservation, move/undo, unchanged incoming forecast',flush=True);p.close()
 b.close()
