from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);let a=g.units[3],b=g.units[0];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});Object.assign(a,{q:5,r:5,face:0,sensorHits:2});a.slots[0].filter(s=>s?.label==='Sensors').forEach(s=>s.hit=true);Object.assign(b,{q:4,r:6,face:3});g.units.filter(u=>u!==a&&u!==b).forEach(u=>u.dead=true);g.first='E';g.queue=phaseQueue(g.units,'E');while(g.phase==='move')g.commitMove(g.movementOrder(g.pending(g.queue[0])[0]));g.ai();if(a.torsoTwist!==1||g.orders[0].ws.length)throw Error('incorrect pass');g=restoreCheckpoint(checkpoint(g));g.commitFire(g.pending('P')[0],null,[]);g.resolveWeapons();a=g.units[3];if(choosePhysical(a,[g.units[0]],g.tiles).length!==2)throw Error('missing punches');setUnit(g.units[0]);render();}''')
  assert p.evaluate('g.units[3].torsoTwist===1 && g.phase==="physical"');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  p.evaluate("""()=>{let h=new Game([4,4,4]),u=h.units[0];beginDamagePhase(u);for(let i of [3,4,5,6]){let ds=[i<6?1:4,i%6+1];criticalCheck(u,1,{roll:()=>8,die:()=>ds.shift()});}u.prone=true;if(u.gyroHits!==2||pilotTN(u)!==11||!u.slots[1].filter(s=>s?.label==='Gyro').every(s=>s.hit))throw Error('gyro overflow');if(checkpoint(restoreCheckpoint(checkpoint(h)))!==checkpoint(h))throw Error('gyro checkpoint');}""")
  print(f'PASS {w}x{h}: twist-only pass enables two punches; gyro cap and checkpoint',flush=True);p.close()
 b.close()
