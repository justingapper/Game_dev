from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);let a=g.units[3],b=g.units[0];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});Object.assign(a,{q:5,r:5,face:0,prone:true});Object.assign(b,{q:6,r:5,face:3});g.units.filter(u=>u!==a&&u!==b).forEach(u=>u.dead=true);g.first='E';g.queue=phaseQueue(g.units,'E');let raw=checkpoint(g);if(chooseStandMode(a,g.units,g.tiles)!=='walk'||raw!==checkpoint(g))throw Error('incorrect or mutating forecast');let old=Math.random;try{Math.random=()=>.999;g.aiMove(a);}finally{Math.random=old;}if(!a.moved||a.prone||a.mode!=='walk')throw Error('AI did not stand with walk');setUnit(b);render();}''')
  assert p.evaluate('g.units[3].standMode==="walk" && g.queue[0]==="P"');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: AI chooses and executes walking stand with close target',flush=True);p.close()
 b.close()
