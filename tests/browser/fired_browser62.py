from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([0,0,0]),a=x.units[0],b=x.units[3];for(let t of x.tiles.values())Object.assign(t,{terrain:'clear',elevation:0});Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:6,r:5,face:3});x.first='P';x.queue=phaseQueue(x.units,'P');while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));while(x.phase==='fire'){let u=x.pending(x.queue[0])[0];x.commitFire(u,u===a?b:null,u===a?[0,1]:[],0);}x.prepareWeaponRolls(()=>2);x.resolveWeapons();return checkpoint(x)}''')
  for patch in ['x.units[0].firedLocations=[]','x.units[0].added=0','x.units[0].restartAttemptRound=x.round+1']:
   bad=p.evaluate('''([raw,patch])=>{let x=JSON.parse(raw);eval(patch);return JSON.stringify(x)}''',[raw,patch]);p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert 'unavailable or incompatible' in p.locator('#savedInfo').inner_text();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad;assert p.evaluate('g===null')
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);assert p.locator('#resumeBattle').is_visible();p.locator('#resumeBattle').click();assert p.evaluate('g.phase')=='physical';assert p.evaluate('g.units[0].added')==4;assert p.evaluate('g.physicalOptions(g.units[0]).every(o=>o.limb!=="RA")');assert p.evaluate('g.physicalOptions(g.units[0]).some(o=>o.limb==="LA")');assert not errors,errors
  print(f'PASS {w}x{h}: corrupted fired mounts, weapon heat and reactor dates rejected; valid missed shots prevent same-arm punch after resume (mock storage)',flush=True);p.close()
 b.close()
