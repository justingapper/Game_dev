from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([9,4,9]);x.first='P';x.queue=phaseQueue(x.units,'P');while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));x.pending('P')[0].shutdown=true;return checkpoint(x)}''')
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);p.locator('#resumeBattle').click();p.wait_for_selector('#confirmFire',state='attached');assert p.locator('[data-twist="-1"]').is_disabled();assert p.locator('[data-twist="1"]').is_disabled();assert p.locator('[data-twist="0"]').is_enabled();assert p.evaluate('tw===0 && chosen.size===0');p.locator('#confirmFire').click();assert p.evaluate('g.units[0].fired && g.units[0].torsoTwist===0');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: immobile twist controls disabled; neutral pass advances normally',flush=True);p.close()
 b.close()
