from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  result=p.evaluate('''()=>{g=new Game([0,0,0]);let a=g.units[0],b=g.units[3];Object.assign(a,{q:5,r:5,face:5});for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:5});for(let k of ['5,5','6,5','7,5','6,4','7,4'])Object.assign(g.tiles.get(k),{terrain:'clear',elevation:0});g.tiles.get('6,5').terrain='rubble';Object.assign(g.tiles.get('6,4'),{terrain:'water',elevation:-1});Object.assign(b,{q:7,r:1,face:3});g.tiles.get('7,1').elevation=0;for(let u of g.units)if(u!==a&&u!==b)u.dead=true;g.first='P';g.queue=phaseQueue(g.units,'P');let o=chooseMove(a,g.units,g.tiles);let route=o.preview.route;g.commitMove(o,{roll:()=>4,die:()=>1});let path=g.movementVisuals[0].path.map(h=>[h.q,h.r]);setUnit(a);render();return {route,prone:a.prone,position:[a.q,a.r],path};}''')
  assert result=={'route':'avoid','prone':False,'position':[7,4],'path':[[6,4],[7,4]]},result
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: AI alternate, deterministic terrain check, route playback data, no overflow or JS errors',flush=True);p.close()
 b.close()
