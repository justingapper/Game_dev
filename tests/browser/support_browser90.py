from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);let a=g.units[0],b=g.units[3];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});Object.assign(a,{q:5,r:5,face:4,prone:true,supportArm:'RA'});Object.assign(b,{q:9,r:5,face:3});g.units.filter(u=>u!==a&&u!==b).forEach(u=>u.dead=true);g.first='P';g.queue=phaseQueue(g.units,'P');let raw=checkpoint(g),o=chooseMove(a,g.units,g.tiles);if(o.preview||raw!==checkpoint(g))throw Error('unexpected rotation or mutation');g.commitMove(o);g.commitMove(g.movementOrder(b));let f=chooseSupportFire(a,[b],g.tiles);if(f.supportArm!=='LA'||!f.ws.includes(1))throw Error('wrong support plan');g.commitFire(a,b,f.ws,f.tw,f.aims,{},f.supportArm);setUnit(a);render();}''')
  assert p.evaluate('g.units[0].supportArm==="LA" && g.units[0].face===4 && g.units[0].fired');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: prone hold and deferred support-arm fire commit',flush=True);p.close()
 b.close()
