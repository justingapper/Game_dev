from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([4,4,4]);for(let h of x.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let i=0;i<3;i++){Object.assign(x.units[i],{q:5,r:3+i*3,face:0});Object.assign(x.units[i+3],{q:6,r:3+i*3,face:3});}x.first='E';x.queue=phaseQueue(x.units,x.first);while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));while(x.phase==='fire')x.commitFire(x.pending(x.queue[0])[0],null,[],0);x.resolveWeapons();for(let i=0;i<3;i++){let a=x.pending(x.queue[0])[0];x.commitPhysical(a,x.physicalOptions(a).filter(o=>!o.kick).map(o=>o.id));}return checkpoint(x)}''')
  for patch in ['x.physicalActivations.reverse()','x.physicalActivations[0]=x.physicalActivations[2]','x.physicalActivations.pop()','[x.queue[0],x.queue[1]]=[x.queue[1],x.queue[0]]','x.physicalOrders=[...x.physicalOrders.slice(2),...x.physicalOrders.slice(0,2)]','[x.physicalOrders[1],x.physicalOrders[2]]=[x.physicalOrders[2],x.physicalOrders[1]]']:
   bad=p.evaluate('''([raw,patch])=>{let x=JSON.parse(raw);eval(patch);return JSON.stringify(x)}''',[raw,patch]);p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);assert p.locator('#resumeBattle').is_visible();p.locator('#resumeBattle').click();assert p.evaluate('g.phase')=='physical';assert p.evaluate('g.physicalActivations.join()')=='E0,P0,E1';assert p.evaluate('g.physicalOrders.map(o=>o.a.id).join()')=='E0,E0,P0,P0,E1,E1';assert not errors,errors
  print(f'PASS {w}x{h}: physical activation ledger and order chronology rejected; valid physical checkpoint resumes (mock storage)',flush=True);p.close()
 b.close()
