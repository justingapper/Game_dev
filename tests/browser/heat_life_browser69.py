from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([6,6,6]),u=x.units[0];u.heat=31;u.armor[0]=4;u.ammo.forEach(a=>a.n=1);let rs=[2,2,12,12,12,8,7,3],ds=[1,1];x.phase='heat';x.finishRound({roll:()=>rs.shift(),die:()=>ds.shift()},true);if(rs.length||ds.length||u.lifeSupportHits!==1||u.pilotWounds!==2||x.heatPending.life!==0)throw Error('bad fixture');return checkpoint(x)}''')
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);p.locator('#resumeBattle').click();assert p.evaluate('g.phase')=='heatChoice';assert p.locator('#heatChoicePanel').is_visible()
  p.evaluate('''()=>{let rs=[.999,.999,.999,.999,.4,.5,.999,.999];Math.random=()=>rs.shift()??.999}''');p.locator('[data-heat-ammo="LRM5"]').click()
  assert p.evaluate('g.phase === "end" && g.units[0].pilotWounds === 5 && g.units[0].ammo[1].n === 0 && g.log.filter(e=>e.includes("damaged life support: heat 19, 1 pilot wound")).length===1');assert not errors,errors
  print(f'PASS {w}x{h}: newly destroyed life support applies heat wound on resumed ammunition decision (mock storage)',flush=True);p.close()
 b.close()
