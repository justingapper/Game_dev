from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(844,390),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{let o=__bt.order,p=[...o.ranges.walk.values()].flat().find(p=>p.steps>0);o.select(p.q,p.r,p.mode,p.face);render();g.log=Array.from({length:25003},(_,i)=>`Event ${i}${i%500===0?' critical: gyro':''}${i===0?' &amp; literal':''}`);g.highlights=[];render();window.testRaw=checkpoint(g);window.testDraft=JSON.stringify(o.preview);}''')
  assert '&amp; literal' in p.locator('#log > div').first.inner_text()
  p.locator('#openBattleLog').click();entries=p.locator('#battleLogEntries > div');assert entries.count()==100;assert '25003 of 25003' in p.locator('#battleLogCount').inner_text();assert p.locator('#battleLogPrev').is_disabled();assert p.locator('#battleLogPage').inner_text()=='1 / 251'
  p.locator('#battleLogNext').click();assert entries.first.inner_text().startswith('Event 100');assert entries.count()==100
  p.evaluate('render()');assert entries.first.inner_text().startswith('Event 100')
  p.locator('#battleLogPrev').click();assert entries.first.inner_text().startswith('Event 0');assert p.locator('#battleLogPrev').is_disabled()
  p.evaluate('battleLogPage=250;renderBattleLog(false)');assert entries.count()==3;assert entries.last.inner_text()=='Event 25002';assert p.locator('#battleLogNext').is_disabled()
  p.locator('#battleLogSearch').fill('EVENT 25002');assert entries.count()==1;assert entries.first.inner_text()=='Event 25002';assert not p.locator('#battleLogPager').is_visible()
  p.locator('#battleLogSearch').fill('');p.locator('#battleLogMajor').click();assert entries.count()==51;assert not p.locator('#battleLogPager').is_visible();assert '51 of 25003' in p.locator('#battleLogCount').inner_text()
  p.locator('#battleLogMajor').click();assert entries.count()==100;assert p.locator('#battleLogPage').inner_text()=='1 / 251'
  assert p.evaluate('''()=>{let r=document.getElementById('battleLogDialog').getBoundingClientRect(),f=document.getElementById('battleLogPager').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight+1&&f.bottom<=r.bottom+1}''')
  p.locator('#closeBattleLog').click();assert p.evaluate('checkpoint(g)===testRaw && JSON.stringify(__bt.order.preview)===testDraft');assert not errors,errors
  print(f'PASS {w}x{h}: 25003 events, bounded DOM, navigation, final partial page, full-history search/filter, literal text, unchanged checkpoint/draft',flush=True);p.close()
 b.close()
