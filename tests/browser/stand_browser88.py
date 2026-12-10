from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{g=new Game([4,4,4]);g.first='P';g.queue=phaseQueue(g.units,'P');let a=g.units[0];a.prone=true;setUnit(a);render();}''')
  assert '2 MP' in p.locator('#standRiskNote').inner_text() and '83' in p.locator('#standRiskNote').inner_text();assert '83' in p.locator('#quick .qnote').inner_text();assert 'immediate' in p.locator('#command').inner_text();p.evaluate('Math.random=()=>0.999');p.locator('[data-stand="walk"]').click();assert p.evaluate('!sel.prone && sel.standSpent===2 && sel.standHeat===1');assert p.locator('#standRiskNote').count()==0;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
  print(f'PASS {w}x{h}: exact stand probability/cost and real standing attempt',flush=True);p.close()
 b.close()
