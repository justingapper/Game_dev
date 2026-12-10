from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html)
  raw=p.evaluate('''()=>{let x=new Game([6,6,6]),a=x.units[0],b=x.units[1];Object.assign(a,{prone:true,lifeSupportHits:1,torsoTwist:1});Object.assign(x.tiles.get(key(a.q,a.r)),{terrain:'water',elevation:-1});b.heat=31;b.ammo.forEach(a=>a.n=1);let rs=[12,3];x.phase='heat';x.finishRound({roll:()=>rs.shift(),die:()=>{throw Error('unexpected die')}},true);if(rs.length||x.heatPending.id!=='P1'||a.pilotWounds!==0||a.torsoTwist!==1)throw Error('bad fixture');return checkpoint(x)}''')
  p.evaluate('''raw=>{localStorage.setItem(SAVE_KEY,raw);refreshResume()}''',raw);p.locator('#resumeBattle').click();assert p.evaluate('g.phase')=='heatChoice';assert p.locator('#heatChoicePanel').is_visible()
  p.evaluate('''()=>{let rs=[.999,.999,.999,.999,.4,.5,.999,.999];Math.random=()=>rs.shift()??.999}''');assert 'pilot wounds' in p.locator('#command [data-heat-ammo="LRM5"]').inner_text(); control=p.locator('#quick [data-quick-heat="LRM5"]'); assert control.is_visible(); assert '5 dmg' in control.inner_text(); control.tap()
  assert p.evaluate('g.phase === "end" && g.units[0].pilotWounds === 1 && g.units[0].torsoTwist === 0 && g.units[1].pilotWounds === 2 && g.log.filter(e=>e.includes("fully submerged")).length===1');assert not errors,errors
  print(f'PASS {w}x{h}: mobile direct ammunition choice after checkpoint reload (mock storage)',flush=True);p.close()
 b.close()
