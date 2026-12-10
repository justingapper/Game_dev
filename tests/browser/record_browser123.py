from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html)
  p.locator('#count').select_option('5'); picks=p.locator('.pick');assert picks.count()==5
  for i,n in enumerate([5,6,7,12,14]):picks.nth(i).select_option(str(n))
  p.locator('#begin').click();p.wait_for_selector('#confirmMove');assert p.evaluate('g.units.length===10');assert p.evaluate('g.units.every(u=>u.slots.flat().length===78)')
  link=p.locator('.sheet-source').first;assert link.get_attribute('href').endswith('#page=7');assert link.get_attribute('target')=='_blank';assert link.get_attribute('rel')=='noopener noreferrer';assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: audited five-unit lance deploys with correct record sheet reference',flush=True);p.close()
 b.close()
