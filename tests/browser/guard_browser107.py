from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  p.evaluate('''()=>{let a=g.units[0],b=g.units[3],w=a.weap[1],original=b.q,geometry=prepareFireGeometry(a,b,g.tiles);for(let q of [Infinity,NaN,1e100,'2',2.5]){b.q=q;let d=losDetails(a,b,g.tiles);if(!d.blocked||d.split||d.path.length||aimLocations(a,b,w,g.tiles,geometry).length||shotDetails(a,b,w,g.tiles,0,null,false,geometry).tn!==99)throw Error('invalid geometry permitted');}b.q=original;setUnit(a);render();}''')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: malformed endpoint guard, stale geometry rejection, normal battle restored',flush=True);p.close()
 b.close()
