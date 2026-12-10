from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  p.evaluate('''()=>{g=new Game([4,4,4]);g.first='P';g.queue=phaseQueue(g.units,'P');for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}Object.assign(g.units[0],{q:4,r:4,face:0});Object.assign(g.units[3],{q:7,r:4,face:3,mode:'run',steps:5});setUnit(g.units[0]);}''')
  before=p.evaluate('checkpoint(g)');p.locator('#scoutTarget').select_option('all');box=p.locator('#scoutLanceResult');assert box.count()==1;assert box.locator('[data-threat-unit]').count()==3;assert 'if all living enemies target this Mech' in box.inner_text();assert p.evaluate('''()=>{let p=[...order.ranges.walk.values()].flat().find(p=>p.steps>=3&&p.r===4&&p.q<4);if(!p)return false;order.select(p.q,p.r,'walk',p.face);render();return true;}''');assert 'Preview position' in box.inner_text();assert p.evaluate('checkpoint(g)')==before;p.locator('#undo').click();assert 'Current position' in box.inner_text();assert p.evaluate('checkpoint(g)')==before;p.locator('#scoutTarget').select_option('E0');assert p.locator('.scout-threat').count()>0;assert not box.count();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: all-enemy exposure, preview, undo and single-enemy inspection',flush=True);p.close()
 b.close()
