from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([8,8,8]);let a=g.units[3],b=g.units[0];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let u of g.units)if(u!==a&&u!==b)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:4,r:6,face:3});g.first='E';g.queue=phaseQueue(g.units,'E');while(g.phase==='move')g.commitMove(g.movementOrder(g.pending(g.queue[0])[0]));Object.assign(b,{mode:'run',steps:5});let raw=checkpoint(g),f=chooseJointFire(a,[b],g.tiles);if(f.ws.join()!=='0,1'||raw!==checkpoint(g))throw Error('joint forecast');g.ai(true);if(a.firedLocations.includes('RA')||g.losPending)throw Error('AI limb reservation');g=restoreCheckpoint(checkpoint(g));setUnit(g.units[0]);render();}''')
  assert p.evaluate('g.units[3].fired && !g.units[3].firedLocations.includes("RA")');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: joint declaration AI reserves arm and restores checkpoint',flush=True);p.close()
 b.close()
