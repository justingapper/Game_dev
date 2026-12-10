from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([4,4,4,4,4]);x.units.filter(u=>u.side==='E'&&u.i>=2).forEach(u=>u.dead=true);x.first='E';x.queue=phaseQueue(x.units,x.first);while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));for(let i=0;i<2;i++)x.commitFire(x.pending(x.queue[0])[0],null,[],0);return checkpoint(x)}''')
  for patch in ['x.orders.reverse()','[x.queue[0],x.queue[1]]=[x.queue[1],x.queue[0]]','x.first="P"','x.phase="resolve";x.queue=[]']:
   bad=p.evaluate('''([raw,patch])=>{let x=JSON.parse(raw);eval(patch);return JSON.stringify(x)}''',[raw,patch]);p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);p.locator('#resumeBattle').click();assert p.evaluate('g.phase')=='fire';assert p.evaluate('g.queue.join()')=='P,E,P,P,P';assert p.evaluate('g.orders.map(o=>o.a.id).join()')=='E0,P0';assert not errors,errors
  print(f'PASS {w}x{h}: invalid declaration chronology and skipped phase rejected; unequal-lance checkpoint resumes (mock storage)',flush=True);p.close()
 b.close()
