from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740),(844,390)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{window.prefStore=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>prefStore.get(k)??null,setItem:(k,v)=>prefStore.set(k,String(v)),removeItem:k=>prefStore.delete(k)}})}''');p.set_content(html);p.locator('#setupBiome').select_option('valley');p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  assert p.locator('#map .hex').count()==544;assert p.locator('#map .hex[data-terrain=water] title').count()>0
  p.evaluate('''()=>{window.rngCount=0;Math.random=()=>{rngCount++;return .5};let k=[...order.ranges.walk.keys()].find(k=>k!==key(sel.q,sel.r));let [q,r]=k.split(',').map(Number);order.select(q,r,'walk');render()}''')
  before=p.evaluate('checkpoint(g)');preview=p.evaluate('JSON.stringify(order.preview)');original=p.evaluate('terrainCacheURL');assert len(original)>10000
  p.locator('#terrainQuick').click();urls=set()
  for biome in ['valley','woodland','alpine','badlands','snow','ash','scenic']:
   p.locator('#terrainBiome').select_option(biome);assert p.locator('#map').get_attribute('data-biome')==biome;urls.add(p.evaluate('terrainCacheURL'));assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('JSON.stringify(order.preview)')==preview
  assert len(urls)==7
  p.locator('#terrainBiome').select_option('valley');assert p.evaluate('terrainCacheURL')==original
  for view in ['overhead','oblique']:
   p.locator('#terrainView').select_option(view);assert p.locator('#map').get_attribute('data-view')==view;assert p.evaluate('checkpoint(g)')==before;assert p.evaluate('JSON.stringify(order.preview)')==preview
  assert p.evaluate('rngCount')==0;assert p.evaluate('JSON.parse(localStorage.getItem(TERRAIN_PREF_KEY)).view')=='oblique'
  p.locator('#closeTerrain').click();p.locator('#fit').click();p.screenshot(path=f'terrain119-{w}.png');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  # Actual click hits the correct projected hex with transparent SVG polygon above terrain.
  p.evaluate('''()=>{zoomTo(1.5,true);window.hitKey=key(order.preview.q,order.preview.r);let e=[...map.querySelectorAll('.hex')].find(e=>key(+e.dataset.q,+e.dataset.r)===hitKey),pt=new DOMPoint(...xy(order.preview.q,order.preview.r)).matrixTransform(map.getScreenCTM());window.hitPoint=[pt.x,pt.y];}''')
  assert p.evaluate('''()=>{let [x,y]=hitPoint,e=document.elementFromPoint(x,y);return e?.closest('.hex')&&key(+e.dataset.q,+e.dataset.r)===hitKey||!!e?.closest('.unit')}''')
  print(f'PASS {w}x{h}: seven distinct deterministic biomes, two camera views, 544 projected hexes, preview and checkpoint unchanged, zero RNG, persistence and hit testing',flush=True);p.close()
 b.close()
