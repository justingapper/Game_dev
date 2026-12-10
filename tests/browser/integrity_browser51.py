from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([4,4,4]);x.first='P';x.phase='fire';x.queue=['P','E','P','E','P','E'];x.commitFire(x.units[0],null,[],0);return checkpoint(x)}''')
  bad=p.evaluate('''raw=>{let x=JSON.parse(raw);x.orders.push(structuredClone(x.orders[0]));return JSON.stringify(x)}''',raw)
  p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert 'unavailable or incompatible' in p.locator('#savedInfo').inner_text();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad;assert p.evaluate('g===null')
  missing=p.evaluate('''raw=>{let x=JSON.parse(raw);x.orders=[];return JSON.stringify(x)}''',raw)
  p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',missing);assert not p.locator('#resumeBattle').is_visible();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==missing;assert p.evaluate('g===null')
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);assert p.locator('#resumeBattle').is_visible();p.locator('#resumeBattle').click();assert p.evaluate('g.orders.filter(o=>o.a.id==="P0").length')==1;assert p.evaluate('g.phase')=='fire';assert not errors,errors
  print(f'PASS {w}x{h}: duplicate and missing declarations rejected without replacing saved data; valid checkpoint resumes normally (mock storage)',flush=True);p.close()
 b.close()
