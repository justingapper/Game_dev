from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(320,667),(390,844),(844,390),(1440,900)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_content(html);p.locator('#count').select_option('5');p.locator('#begin').click()
  p.evaluate('''()=>{for(let u of g.units)u.unconscious=true;renderTeams()}''')
  assert p.locator('#teams .u').count()==10
  sizes=p.locator('#teams .u span').evaluate_all('''els=>els.map(e=>({name:e.textContent,scroll:e.scrollWidth,width:e.clientWidth,sh:e.scrollHeight,h:e.clientHeight,wrap:getComputedStyle(e).whiteSpace}))''')
  assert all(x['scroll']<=x['width']+1 and x['sh']<=x['h']+1 and x['wrap']=='normal' for x in sizes),sizes
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  assert p.locator('#scroll').evaluate('(e)=>e.clientHeight>0')
  last=p.locator('#teams .u[data-id="P4"]');last.scroll_into_view_if_needed();assert last.is_visible();p.screenshot(path=f'roster53-{w}.png')
  assert not errors,errors
  print(f'PASS {w}x{h}: five per side, full wrapped names even with unconscious status, scrollable roster, visible map, no overflow or JS errors',flush=True);p.close()
 b.close()
