from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);let a=g.units[0],b=g.units[3];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let u of g.units)if(u!==a&&u!==b)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:10,r:5,face:3});Object.assign(g.tiles.get(key(6,5)),{terrain:'woods',elevation:1});g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);render();window.rngCount=0;Math.random=()=>{rngCount++;return .5};}''')
  before=p.evaluate('checkpoint(g)');p.locator('[data-overlay=hit]').click();assert p.locator('#overlayMount').is_visible();p.locator('#overlayMount').select_option('0');assert p.evaluate('overlayMount===0');assert p.evaluate('''()=>Array.from(tacticalCells()).every(([k,v])=>{let opt=tacticalRangeEntries(order,mode).get(k)[0];let f=movementMountForecast(movementLOSPreview(sel,g.units[3],g.tiles,opt),g.tiles,0);return Math.abs(v-(f?.probability||0)*100)<1e-8})''')
  assert p.locator('.tactical-cell[data-hex="6,5"] .tactical-terrain').text_content()=='L1';p.locator('[data-overlay=damage]').click();assert p.locator('#overlayMount').input_value()=='0';assert p.evaluate('''()=>Array.from(tacticalCells()).every(([k,v])=>{let opt=tacticalRangeEntries(order,mode).get(k)[0];let f=movementMountForecast(movementLOSPreview(sel,g.units[3],g.tiles,opt),g.tiles,0);return Math.abs(v-(f?.damage||0))<1e-8})''')
  p.locator('[data-overlay=net]').click();assert p.locator('#overlayMount').is_hidden();v=p.evaluate('Array.from(tacticalCells())');p.evaluate('overlayMount=null;render()');assert p.evaluate('Array.from(tacticalCells())')==v
  assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('rngCount')==0;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  p.locator('[data-overlay=hit]').click();p.locator('#overlayMount').select_option('1');p.screenshot(path=f'mount117-{w}.png');print(f'PASS {w}x{h}: single mount hit and damage, terrain labels, net salvo invariance, no state or dice mutation',flush=True);p.close()
 b.close()
