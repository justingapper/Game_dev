from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740),(844,390)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{window.prefStore=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>prefStore.get(k)??null,setItem:(k,v)=>prefStore.set(k,String(v)),removeItem:k=>prefStore.delete(k)}})}''');p.set_content(html)
  previews=set()
  for biome in ['valley','woodland','alpine','badlands','snow','ash','scenic']:
   p.locator('#setupBiome').select_option(biome);assert p.locator('#setupTerrainDescription').inner_text();previews.add(p.evaluate("document.getElementById('setupTerrainPreview').toDataURL()"))
  assert len(previews)==7
  p.locator('#setupBiome').select_option('alpine');p.screenshot(path=f'layout120-setup-{w}.png');p.locator('#begin').click();p.wait_for_selector('#confirmMove');assert p.locator('#map .hex').count()==544
  assert p.evaluate("JSON.stringify([...g.tiles])===JSON.stringify([...makeBoard('alpine')])")
  p.evaluate('''()=>{let k=[...order.ranges.walk.keys()].find(k=>k!==key(sel.q,sel.r));let [q,r]=k.split(',').map(Number);order.select(q,r,'walk');render()}''')
  before=p.evaluate('checkpoint(g)');preview=p.evaluate('JSON.stringify(order.preview)');p.locator('#terrainQuick').click();p.locator('#terrainBiome').select_option('snow');p.locator('#closeTerrain').click();assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('JSON.stringify(order.preview)')==preview
  p.locator('#new').click();p.locator('#setupBiome').select_option('ash');p.locator('#cancel').click();assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('JSON.stringify(order.preview)')==preview;assert p.locator('#map').get_attribute('data-biome')=='snow'
  p.locator('#fit').click();p.screenshot(path=f'layout120-battle-{w}.png');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: seven distinct preview maps, alpine deployed, cosmetic change and cancelled setup preserve exact board and preview',flush=True);p.close()
 b.close()
