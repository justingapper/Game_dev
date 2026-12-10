from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([4,4,4]);x.first='P';x.queue=phaseQueue(x.units,'P');let t=[...x.tiles.values()].find(h=>h.terrain==='water');t.depth=-t.elevation;return checkpoint(x)}''')
  bad=p.evaluate('''raw=>{let x=JSON.parse(raw);x.tiles.find(([,h])=>h.terrain==='water')[1].depth=99;return JSON.stringify(x)}''',raw)
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad;assert p.evaluate('g===null')
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);p.locator('#resumeBattle').click();p.wait_for_selector('#confirmMove',state='attached');assert p.evaluate('g.phase==="move"');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: contradictory water depth rejected, consistent explicit depth resumes, no page overflow or JS errors',flush=True);p.close()
 b.close()
