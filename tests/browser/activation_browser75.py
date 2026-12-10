from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  assert p.evaluate('''()=>{let x=new Game([4,4,4]);x.first='P';x.queue=phaseQueue(x.units,'P');let u=x.alive('E')[0];u.prone=true;let raw=checkpoint(x);try{x.aiMove(u);return false}catch(e){if(!e.message.includes('Invalid AI movement'))return false}x.ai(true);return checkpoint(x)===raw&&['completeMovementActivation','skipPhysical','completeHeatUnit'].every(k=>x[k]===undefined)}''')
  p.locator('#confirmMove').click();p.wait_for_function('g.phase!=="move" || g.queue[0]==="P"');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors;print(f'PASS {w}x{h}: stale AI activation rejected; normal UI advances',flush=True);p.close()
 b.close()
