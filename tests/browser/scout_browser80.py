from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  p.evaluate('''()=>{g=new Game([4,4,4]);g.first='P';g.queue=phaseQueue(g.units,'P');for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}Object.assign(g.units[0],{q:4,r:4,face:0});Object.assign(g.units[3],{q:6,r:4,face:3});g.tiles.get('5,4').elevation=2;setUnit(g.units[0]);}''')
  before=p.evaluate('checkpoint(g)');p.locator('#scoutTarget').select_option('E0');assert 'Blocked' in p.locator('#scoutResult').inner_text();assert p.locator('.scout-trace').count()==1
  assert p.evaluate('''()=>{if(!order.select(5,3,'walk',0))return false;render();return true;}''');assert 'Preview position' in p.locator('#scoutResult').inner_text();assert 'Clear LOS' in p.locator('#scoutResult').inner_text();assert p.locator('.scout-weapons').count()>0;assert 'TN ' in p.locator('.scout-weapons').first.inner_text();assert 'not a combined salvo' in p.locator('#scoutResult').inner_text();assert p.locator('.scout-salvo').count()>0;assert 'projected end heat' in p.locator('.scout-salvo').first.inner_text();assert p.evaluate('''()=>{let info=scoutPreview(),plans=movementSalvoForecast(info,g.tiles);return plans.some(x=>x.ws.length>0)&&plans.every(x=>x.weaponHeat>=0&&x.end>=0)}''');assert p.evaluate('checkpoint(g)')==before
  p.locator('#undo').click();assert 'Blocked' in p.locator('#scoutResult').inner_text();assert p.evaluate('checkpoint(g)')==before
  p.locator('#scoutTarget').select_option('');assert p.locator('.scout-trace').count()==0;assert p.locator('#scoutResult').count()==0;assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: legal salvo and heat forecast, current/preview LOS, undo, deselect, no overflow or JS errors',flush=True);p.close()
 b.close()
