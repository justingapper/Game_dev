from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  assert p.evaluate("""()=>{let x=new Game([4,4,4]);x.first='P';x.queue=phaseQueue(x.units,'P');while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));let a=x.pending('P')[0],raw=checkpoint(x);for(let b of [a,x.alive('P')[1],{...x.alive('E')[0]}]){try{x.commitFire(a,b,[],0);return false}catch(e){if(!e.message.includes('Invalid enemy target'))return false}}if(checkpoint(x)!==raw)return false;x.commitFire(a,null,[],0);return checkpoint(restoreCheckpoint(checkpoint(x)))===checkpoint(x)}""")
  p.locator('#confirmMove').click();p.wait_for_function('g.phase!=="move" || g.queue[0]==="P"');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors;print(f'PASS {w}x{h}: invalid empty salvo rejected; legitimate pass restores; normal UI advances',flush=True);p.close()
 b.close()
