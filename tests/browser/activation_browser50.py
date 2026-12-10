from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{let a=sel;order.activation='stale';}''');before=p.evaluate('checkpoint(g)');p.locator('#confirmMove').click();assert p.evaluate('checkpoint(g)')==before;assert p.locator('#moveDraftNotice').is_visible();assert 'no movement was committed' in p.locator('#moveDraftNotice').inner_text();assert p.evaluate('order.activation===movementActivation(sel)');p.locator('#confirmMove').click();assert p.evaluate('checkpoint(g)')!=before;assert not errors,errors
  print(f'PASS {w}x{h}: stale move rejection and usable refreshed controls, no change to checkpoint until valid confirmation',flush=True);p.close()
 b.close()
