from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  end,over=p.evaluate('''()=>{let x=new Game([4,4,4]);while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));while(x.phase==='fire')x.commitFire(x.pending(x.queue[0])[0],null,[],0);x.resolve();let end=checkpoint(x);x.alive('E').forEach(u=>u.dead=true);x.phase='heat';x.finishRound({roll:()=>12,die:()=>1});return [end,checkpoint(x)]}''')
  for raw,patch in [(end,'x.phase="over"'),(end,'x.units[0].added=1'),(end,'x.units[0].standHeat=1'),(over,'x.phase="end"')]:
   bad=p.evaluate('''([raw,patch])=>{let x=JSON.parse(raw);eval(patch);return JSON.stringify(x)}''',[raw,patch]);p.evaluate('''bad=>{localStorage.setItem(SAVE_KEY,bad);refreshResume()}''',bad);assert not p.locator('#resumeBattle').is_visible();assert p.evaluate('localStorage.getItem(SAVE_KEY)')==bad
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',over);p.locator('#resumeBattle').click();assert p.evaluate('g.phase')=='over';assert p.locator('#next').count()==0;assert p.evaluate('''()=>{try{g.startRound();return false}catch{return g.phase==='over'}}''');assert not errors,errors
  print(f'PASS {w}x{h}: end/terminal corruption rejected, valid victory resumes without next-round action (mock storage)',flush=True);p.close()
 b.close()
