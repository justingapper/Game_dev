from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  result=p.evaluate('''()=>{let g=new Game([3,4,9]),a=g.units[0];Object.assign(a,{q:8,r:6,face:3,heat:3});for(let [j,u] of g.units.slice(3).entries())Object.assign(u,{q:10+j,r:7+j,face:3,moved:true,mode:'walk',steps:3});let before=checkpoint(g),old=chooseMove(a,g.units,g.tiles,{defensive:false,combinedMelee:false}),next=chooseMove(a,g.units,g.tiles,{combinedMelee:false});return {old:movementLanceThreat(a,g.units,g.tiles,old.preview).max,next:movementLanceThreat(a,g.units,g.tiles,next.preview).max,legal:g.movementOrder(a).restorePreview(next.preview),unchanged:checkpoint(g)===before};}''')
  assert abs(result['old']-16.75)<1e-9 and abs(result['next']-12.25)<1e-9 and result['legal'] and result['unchanged'],result
  p.locator('#confirmMove').click();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: defense-aware legal planning, reduced exposure and real movement/AI activation',flush=True);p.close()
 b.close()
