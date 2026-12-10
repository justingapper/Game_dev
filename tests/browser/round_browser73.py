from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  p.locator('#begin').click();p.wait_for_selector('#confirmMove');assert p.locator('#next').count()==0
  assert p.evaluate('''()=>{let raw=checkpoint(g);try{g.startRound();return false}catch(e){return checkpoint(g)===raw&&e.message.includes('End Phase')}}''')
  p.evaluate('''()=>{let u=__bt.sel;u.heat=28+u.cool;render()}''')
  label=p.locator('#moveHeatDetail').inner_text();assert '−5 Walking MP, +4 weapon TN' in label and 'Shutdown avoidance 10+ (16.7% success)' in label,label
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: rendered movement heat penalties and exact shutdown odds, early round advance rejected',flush=True);p.close()
 b.close()
