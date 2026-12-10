from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740),(844,390)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,8,9]);let a=g.units[0],b=g.units[3],c=g.units[4];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let u of g.units)if(u!==a&&u!==b&&u!==c)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:10,r:5,face:3,mode:'run',steps:5});Object.assign(c,{q:13,r:5,face:3,mode:'walk',steps:2});g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);render();window.rngCount=0;Math.random=()=>{rngCount++;return .5};}''')
  before=p.evaluate('checkpoint(g)');values={}
  for overlay in ['hit','damage','incoming','net']:
   btn=p.locator(f'[data-overlay={overlay}]');btn.click();assert btn.get_attribute('aria-pressed')=='true';assert p.locator('#tacticalOverlay').input_value()==overlay;assert p.locator('.tactical-cell').count()>0;values[overlay]=dict(p.evaluate('Array.from(tacticalCells())'));assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('rngCount')==0
  assert all(abs(values['net'][k]-(values['damage'][k]-values['incoming'][k]))<1e-8 for k in values['net']);assert p.locator('#overlayTarget').input_value()=='E0';p.locator('#overlayTarget').select_option('E1');assert p.locator('#scoutTarget').input_value()=='E1';assert dict(p.evaluate('Array.from(tacticalCells())'))!=values['net']
  p.evaluate('''()=>{order.select(6,5,'walk');render()}''');preview=p.evaluate('JSON.stringify(order.preview)');assert preview!='null';p.locator('[data-overlay=damage]').click();assert p.evaluate('JSON.stringify(order.preview)')==preview;p.locator('[data-overlay=move]').click();assert p.locator('.tactical-cell').count()==0
  p.locator('#visualQuick').click();assert p.locator('#visualDialog').is_visible();assert p.locator('[data-visual]').count()==3
  assert p.evaluate('''()=>{const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);return ids.length===new Set(ids).size}''')
  if w==1440:p.screenshot(path='visual-options115.png')
  for style in ['miniature','hybrid','tactical']:
   p.locator(f'[data-visual={style}]').click();assert p.locator('#visualDialog').is_hidden();assert p.locator(f'#map .styled-mech[data-style={style}]').count()>0;assert p.locator('.mech-portrait').count()==int(style=='hybrid');assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('JSON.stringify(order.preview)')==preview;assert p.evaluate('rngCount')==0
   if w==1440:p.screenshot(path=f'visual-{style}115.png')
   p.locator('#visualQuick').click()
  p.locator('#closeVisual').click();p.locator('[data-overlay=hit]').click();assert p.locator('#overlayBar').is_visible();p.screenshot(path=f'overlay115-{w}.png');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: direct toggles, target selection, net arithmetic, no RNG/checkpoint/preview mutation, three visual modes, unique IDs',flush=True);p.close()
 b.close()
