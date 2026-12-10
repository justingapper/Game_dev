from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  result=p.evaluate('''()=>{g=new Game([4,4,4]);for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0,depth:0});let a=g.units[0],b=g.units[3];Object.assign(a,{q:4,r:4,face:0});Object.assign(b,{q:5,r:4,face:3});b.armor[1]=0;let sequence=[['2d6',12],['2d6',12],['d6',3],['2d6',8],['d6',1],['d6',1],['d6',1]],next=kind=>{let x=sequence.shift();if(!x||x[0]!==kind)throw Error('Unexpected dice '+kind);return x[1]};let r=resolvePhysical([physicalOption(a,b,'LA',g.tiles),physicalOption(a,b,'RA',g.tiles)],[a,b],g.tiles,{roll:()=>next('2d6'),die:()=>next('d6')});g.log.push(...r.events);setUnit(a);render();return {engine:b.engineHits,locations:r.attacks.map(x=>x.locationRoll),remaining:sequence.length,events:r.events};}''')
  assert result['engine']==1 and result['locations']==[3,1] and result['remaining']==0,result
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: exact physical hit/critical dice sequence in standalone, no page errors or horizontal overflow',flush=True);p.close()
 b.close()
