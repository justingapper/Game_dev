from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  errors=[]
  def fresh(raw=None):
   p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);p.on('pageerror',lambda e:errors.append(str(e)))
   p.evaluate("""raw=>{let store=new Map(raw?[['bt-tactical-checkpoint-v1',raw]]:[]);Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}""",raw);p.set_content(html);return p
  p=fresh();p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  p.evaluate('''()=>{for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}g.phase='move';g.first='P';for(let a of g.alive('P'))if(a.i!==0)a.dead=true;for(let a of g.units)a.moved=false;let a=g.units[0];Object.assign(a,{q:5,r:5,face:0,prone:true,pilotWounds:5});g.queue=phaseQueue(g.units,'P');setUnit(a);Math.random=()=>0.01;}''')
  p.locator('#command [data-stand="walk"]').click();assert p.evaluate('g.phase')=='over';assert p.evaluate('g.queue.length')==0;assert p.locator('#battleResult h2').inner_text()=='RED LANCE VICTORY';assert p.locator('#mobileUnit').count()==0;assert p.evaluate('g.log[0]').startswith('RED LANCE VICTORY');assert p.evaluate('g.alive("E").every(u=>!u.moved)');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  raw=p.evaluate('localStorage.getItem(SAVE_KEY)');p.close();p=fresh(raw);p.locator('#resumeBattle').click();assert p.evaluate('checkpoint(g)')==raw;assert p.locator('#battleResult h2').inner_text()=='RED LANCE VICTORY';assert p.locator('#mobileUnit').count()==0;p.locator('#battleResult').scroll_into_view_if_needed();p.screenshot(path=f'outcome50-{w}.png');assert not errors,errors
  print(f'PASS {w}x{h}: fatal stand ends immediately, result and log match, no opposing activation, checkpoint restore with mocked storage, no errors or overflow',flush=True);p.close()
 b.close()
