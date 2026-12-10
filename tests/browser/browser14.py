from playwright.sync_api import sync_playwright
from pathlib import Path
p=Path(__file__).parent/'battletech-v127.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'],timeout=8000)
 for width,height in [(1440,900),(390,844)]:
  page=b.new_page(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(p.read_text());page.wait_for_selector('#begin');assert page.locator('#setup').is_visible();assert page.evaluate('__bt.game===null');page.locator('#begin').click();page.wait_for_selector('#confirmMove');assert page.locator('.hex').count()==544
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');assert page.evaluate('innerWidth')==width
  z=page.evaluate('__bt.zoom');page.locator('#plus').click();assert page.evaluate('__bt.zoom')>z
  page.locator('#focus').click()
  # use actual highlighted legal destination, test preview then undo and commit
  coord=page.evaluate('''()=>{let o=__bt.order;let p=[...o.ranges.walk.values()].flat().find(p=>p.steps>0);return [p.q,p.r]}''')
  selector=f'.hex[data-q="{coord[0]}"][data-r="{coord[1]}"]'
  page.locator(selector).click();assert page.evaluate('!!__bt.order.preview')
  before=page.evaluate('[__bt.sel.q,__bt.sel.r]');page.locator('#undo').click();assert page.evaluate('__bt.order.preview===null');assert page.evaluate('[__bt.sel.q,__bt.sel.r]')==before
  page.locator(selector).click();page.locator('#confirmMove').click()
  while page.evaluate('__bt.game.phase')=='move':page.locator('#confirmMove').click()
  while page.evaluate('__bt.game.phase')=='fire':
   if page.locator('[data-los-choice="0"]').is_visible():page.locator('[data-los-choice="0"]').click()
   else:page.locator('#confirmFire').click()
  page.locator('#rollWeapons').click();page.locator('#resolve').click();
  if page.locator('#skipReplay').is_visible():page.locator('#skipReplay').click()
  while page.evaluate('__bt.game.phase')=='physical':page.locator('#confirmPhysical').click()
  if page.evaluate('__bt.game.phase')=='physicalResolve':page.locator('#resolvePhysical').click()
  if page.locator('#skipReplay').is_visible():page.locator('#skipReplay').click()
  page.locator('#next').click();assert page.evaluate('__bt.game.round')==2
  page.locator('#new').click();assert page.locator('#setup').is_visible();page.locator('#cancel').click();assert page.evaluate('__bt.game.round')==2;page.locator('#new').click();page.locator('#count').select_option('5');assert page.locator('.pick').count()==5;page.locator('#begin').click();assert page.evaluate('__bt.game.units.length')==10
  page.screenshot(path=str(p.parent/f'preview-{width}.png'),full_page=True)
  assert not errors,errors
  print(f'PASS {width}×{height}: map, no page overflow, zoom, preview/undo, movement/fire/heat/next round, initial deployment, cancel, 5-unit restart; no JS errors')
  page.close()
 b.close()
