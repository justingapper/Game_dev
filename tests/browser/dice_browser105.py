from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  p.evaluate('''()=>{g.phase='end';let rs=[6,6,9,8];g.startRound(()=>{if(!rs.length)throw Error('unexpected initiative roll');return rs.shift()});if(rs.length)throw Error('unused initiative dice');let a=g.units[1];g.queue=['P'];a.prone=true;g.stand(a,'walk',{roll:()=>5,die:()=>{throw Error('unexpected fall')}});setUnit(a);render();}''')
  p.locator('#openBattleLog').click();search=p.locator('#battleLogSearch');search.fill('initiative tie');assert 'Initiative tie (Blue 6, Red 6)' in p.locator('#battleLogEntries').inner_text();search.fill('stand: PSR');assert 'Blue 2' in p.locator('#battleLogEntries').inner_text() and '5/5: passed' in p.locator('#battleLogEntries').inner_text();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#closeBattleLog').click();assert not errors,errors
  print(f'PASS {w}x{h}: initiative rerolls and identified stand PSR searchable; no overflow or page errors',flush=True);p.close()
 b.close()
