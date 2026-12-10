from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text(); url='https://battletech.test/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(844,390)]:
  errors=[]
  def fresh(raw=None):
   page=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);page.on('pageerror',lambda e:errors.append(str(e)))
   page.evaluate("""raw=>{let store=new Map(raw?[['bt-tactical-checkpoint-v1',raw]]:[]);Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}""",raw)
   page.set_content(html);return page
  p=fresh();p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  assert p.evaluate('localStorage.getItem(SAVE_KEY)')
  p.evaluate('''()=>{for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}g.first='P';g.phase='fire';g.queue=['P','E','P','E','P','E'];for(let [i,a] of g.alive('P').entries())Object.assign(a,{q:4,r:4+i,face:0,fired:false});for(let [i,a] of g.alive('E').entries())Object.assign(a,{q:8,r:4+i,face:3,fired:false,shutdown:true});for(let i=0;i<3;i++){g.commitFire(g.units[i],g.units[i+3],i<2?[1,0]:[],0);g.commitFire(g.units[i+3],null,[],0);}setUnit(g.units[0]);render();}''')
  p.locator('[data-roll-order="2"][data-shift="-1"]').click();assert p.evaluate('g.weaponDeclarationSequence()')==[2,1,0,3,4,5];assert p.locator('[data-roll-order="2"][data-shift="-1"]').is_disabled()
  raw=p.evaluate('localStorage.getItem(SAVE_KEY)');p.close();p=fresh(raw);p.locator('#resumeBattle').click();assert p.evaluate('checkpoint(g)')==raw
  p.evaluate('Math.random=()=>0.99');p.locator('#rollWeapons').click();assert p.evaluate('g.pendingWeaponAttacks()[0].a.id')=='P1';assert p.locator('#weaponRollPanel h2').inner_text()=='Weapon rolls complete';assert 'cluster roll 12 → 10/10 missiles' in p.locator('#weaponRollPanel').inner_text();p.locator('[data-hit-order="1"][data-shift="-1"]').click();assert p.evaluate('g.weaponRolls.order')==[1,0,2,3]
  raw=p.evaluate('localStorage.getItem(SAVE_KEY)');p.close();p=fresh(raw);p.locator('#resumeBattle').click();assert p.evaluate('checkpoint(g)')==raw;assert p.evaluate('g.weaponRolls.order')==[1,0,2,3];assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#weaponRollPanel').scroll_into_view_if_needed();p.screenshot(path=f'weapon49-{w}.png')
  p.locator('#resolve').click();assert p.evaluate('g.phase')!='resolve';assert p.evaluate('JSON.parse(localStorage.getItem(SAVE_KEY)).phase')!='resolve';assert not errors,errors
  print(f'PASS {w}x{h}: exact standalone, mocked storage across two fresh page contexts, pre-roll salvo order, post-hit order, resolve, no overflow or JS errors',flush=True);p.close()
 b.close()
