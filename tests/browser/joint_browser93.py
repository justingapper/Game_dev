from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);let a=g.units[0],b=g.units[3];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:4,r:6,face:3});g.units.filter(u=>u!==a&&u!==b).forEach(u=>u.dead=true);g.first='P';g.queue=phaseQueue(g.units,'P');let raw=checkpoint(g),j=a.weap.find(w=>w.l==='RA').j,forecast=movementMeleeValue(a,[b],g.tiles,{ws:[j],tw:1});if(forecast!==5||raw!==checkpoint(g))throw Error('wrong melee forecast');while(g.phase==='move')g.commitMove(g.movementOrder(g.pending(g.queue[0])[0]));g.commitFire(a,b,[j],1);g.commitFire(b,null,[]);let random=Math.random;try{Math.random=()=>0;g.resolveWeapons();}finally{Math.random=random;}if(g.phase!=='physical'||choosePhysical(a,[b],g.tiles).map(x=>x.limb).join()!=='LA')throw Error('incorrect limb exclusion');g=restoreCheckpoint(checkpoint(g));setUnit(g.units[0]);render();}''')
  assert p.evaluate('g.units[0].firedLocations.join() === "RA" && g.phase === "physical"');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: combined fire/physical forecast, missed-shot mount exclusion and checkpoint',flush=True);p.close()
 b.close()
