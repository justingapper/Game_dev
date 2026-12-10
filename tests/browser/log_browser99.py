from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(844,390),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#begin').click()
  p.evaluate('''()=>{let o=__bt.order,p=[...o.ranges.walk.values()].flat().find(p=>p.steps>0);o.select(p.q,p.r,p.mode,p.face);render();g.log=['Round 99: test kick','Blue Wolverine: critical: Gyro','Red Griffin: falls prone',...Array.from({length:85},(_,i)=>'Older event '+i)];window.testRaw=checkpoint(g);window.testDraft=JSON.stringify(o.preview);}''')
  p.locator('#openBattleLog').click();assert p.locator('#battleLogDialog').is_visible();assert p.locator('#battleLogEntries > div').count()==88;assert p.locator('#battleLogEntries > div').first.inner_text()=='Round 99: test kick';assert p.locator('#battleLogCount').inner_text().startswith('88 of 88')
  p.locator('#battleLogSearch').fill('OLDER EVENT 84');assert p.locator('#battleLogEntries > div').count()==1;assert p.locator('#battleLogEntries > div').inner_text()=='Older event 84'
  p.locator('#battleLogSearch').fill('');p.locator('#battleLogMajor').click();assert p.locator('#battleLogEntries > div').count()==2
  p.locator('#battleLogSearch').fill('nonexistent');assert p.locator('#battleLogEntries > div').inner_text()=='No matching combat events.'
  assert p.evaluate('''()=>{let r=document.getElementById('battleLogDialog').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight+1}''')
  p.locator('#closeBattleLog').click();assert not p.locator('#battleLogDialog').is_visible();assert p.evaluate('checkpoint(g)===testRaw && JSON.stringify(__bt.order.preview)===testDraft');p.locator('#openBattleLog').click();assert p.locator('#battleLogEntries > div').count()==88;p.keyboard.press('Escape');assert not p.locator('#battleLogDialog').is_visible();assert p.evaluate('document.activeElement.id==="openBattleLog"');assert not errors,errors
  print(f'PASS {w}x{h}: complete searchable log, major events, empty results, viewport, focus, unchanged checkpoint and draft',flush=True);p.close()
 b.close()
