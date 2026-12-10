from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([6,6,6]),u=x.units[0];u.heat=31;u.ammo.forEach(a=>a.n=1);u.lifeSupportHits=1;let rs=[12,3];x.phase='heat';x.finishRound({roll:()=>rs.shift(),die:()=>1},true);return checkpoint(x)}''')
  for patch in ['x.heatPending.tn=6','x.heatPending.roll=2','x.heatPending.life=0','x.units[0].added=4','x.units[0].events=[]']:
   bad=p.evaluate('''([raw,patch])=>{let x=JSON.parse(raw);eval(patch);return JSON.stringify(x)}''',[raw,patch]);p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);p.locator('#resumeBattle').click();assert p.evaluate('g.phase')=='heatChoice';assert p.locator('#heatChoicePanel').is_visible();assert '3/4' in p.locator('#heatChoicePanel').inner_text();assert p.evaluate('g.heatPending.life')==1
  p.evaluate('''()=>{let rs=[.999,.999,.999,.999,.4,.5,.999,.999];Math.random=()=>rs.shift()??.999}''');p.locator('[data-heat-ammo="LRM5"]').click();assert p.evaluate('g.units[0].ammo[1].n===0 && g.units[0].heat===19 && g.units[0].pilotWounds===3');assert p.evaluate('g.phase')=='end';assert not errors,errors
  print(f'PASS {w}x{h}: corrupted heat choice rejected; valid resumed choice resolves ammo and life-support damage once (mock storage)',flush=True);p.close()
 b.close()
