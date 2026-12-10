from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([8,8,8]);let a=g.units[3],b=g.units[0];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:2});for(let u of g.units)if(u!==a&&u!==b)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:4,r:6,face:3,mode:'run',steps:5});for(let u of [a,b])g.tiles.get(key(u.q,u.r)).elevation=0;g.first='E';g.queue=phaseQueue(g.units,'E');let before=checkpoint(g),old=chooseMove(a,g.units,g.tiles,{jointFire:false}),next=chooseMove(a,g.units,g.tiles);if(old.preview.face!==1||next.preview!==null||checkpoint(g)!==before)throw Error('joint move mismatch');g.aiMove(a);if(a.face!==0||a.mode!=='hold'||a.torsoTwist!==0||g.orders.length)throw Error('premature declaration');g=restoreCheckpoint(checkpoint(g));setUnit(g.units[0]);render();}''')
  assert p.evaluate('g.units[3].moved && g.units[3].face===0 && g.queue[0]==="P"');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: joint AI movement holds, legal phase advance, checkpoint and render',flush=True);p.close()
 b.close()
