from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  p.locator('#begin').click();p.wait_for_selector('#confirmMove');
  res=p.evaluate('''()=>{let u=makeUnit(0,'P',0,0,0);u.heat=28;let a=heatRisk(u,18);u.shutdown=true;let b=heatRisk(u,18),c=heatRisk(u,13);u.unconscious=true;let d=heatRisk(u,18);u.shutdown=false;let e=heatRisk(u,18);u.shutdown=true;u.voluntaryShutdownRound=1;let f=heatRisk(u,0);return [a,b,c,d,e,f]}''')
  assert all(x in y for x,y in zip(['Shutdown avoidance 6+','Reactor restart requires 6+','Automatic reactor restart','remains shut down','unconscious pilot','Voluntary shutdown persists'],res)),res
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: reactor forecast and deployed movement interface',flush=True);p.close()
 b.close()
