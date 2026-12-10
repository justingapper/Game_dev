from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  assert p.evaluate('''()=>{let before=checkpoint(g);try{g.finishRound({roll(){throw Error('unexpected dice')}},true,1,1);return false}catch(e){return e.message.includes('Heat Phase requires')&&before===checkpoint(g)}}''')
  raw=p.evaluate('''()=>{let x=new Game([4,4,4]);while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));while(x.phase==='fire')x.commitFire(x.pending(x.queue[0])[0],null,[],0);x.resolve();return checkpoint(x)}''');p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);location.hash='';}''',raw)
  assert p.evaluate('''raw=>{let x=restoreCheckpoint(raw);try{x.finishRound();return false}catch(e){return e.message.includes('Heat Phase requires')&&checkpoint(x)===raw}}''',raw)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors;print(f'PASS {w}x{h}: illegal Heat Phase entry rejected, restored End Phase immutable',flush=True);p.close()
 b.close()
