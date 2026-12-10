from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([4,4,4]);x.units[0].ammo[0].n=0;return checkpoint(x)}''')
  for patch in ['x.units[0].ammo[0].n=-1','x.units[0].slots[0][0].label="Heat Sink"','x.units[0].weap[0].l="H"']:
   bad=p.evaluate('''([raw,patch])=>{let x=JSON.parse(raw);eval(patch);return JSON.stringify(x)}''',[raw,patch]);p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert 'unavailable or incompatible' in p.locator('#savedInfo').inner_text();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad;assert p.evaluate('g===null')
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);assert p.locator('#resumeBattle').is_visible();p.locator('#resumeBattle').click();assert p.evaluate('g.units[0].ammo[0].n')==0;assert not errors,errors
  print(f'PASS {w}x{h}: damaged record, mount and ammo rejected without replacing save; valid empty bin resumes (mock storage)',flush=True);p.close()
 b.close()
