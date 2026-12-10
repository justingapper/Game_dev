from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  p.evaluate('''()=>{g=new Game([4,4,4]);g.first='P';g.queue=phaseQueue(g.units,'P');for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}Object.assign(g.units[0],{q:4,r:4,face:0,supportArm:'RA'});Object.assign(g.units[3],{q:7,r:4,face:3});setUnit(g.units[0]);}''')
  before=p.evaluate('checkpoint(g)');p.locator('#scoutTarget').select_option('E0');assert p.locator('.scout-alternatives').count()==0
  assert p.evaluate('''()=>{if(!order.toggleDrop('walk'))return false;render();return true;}''');assert 'Supporting arm: LA' in p.locator('.scout-salvo').first.inner_text();assert 'PPC' in p.locator('.scout-salvo').first.inner_text();p.locator('.scout-alternatives summary').click();assert 'Supporting arm: RA' in p.locator('.scout-alternatives .scout-salvo').inner_text();assert p.evaluate('checkpoint(g)')==before
  p.locator('#undo').click();assert p.locator('.scout-alternatives').count()==0;assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: prone support plans, legal PPC, alternate support arm, undo, unchanged checkpoint and no errors',flush=True);p.close()
 b.close()
