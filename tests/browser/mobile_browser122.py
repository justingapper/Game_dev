from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v127.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740),(844,390)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  p.evaluate('window.before=checkpoint(g)');p.locator('#fit').click()
  assert p.evaluate('''()=>map.getBoundingClientRect().width<=scroll.clientWidth+1&&map.getBoundingClientRect().height<=scroll.clientHeight+1&&scroll.scrollLeft===0&&scroll.scrollTop===0'''),p.evaluate('''()=>[zoom,scroll.clientWidth,scroll.clientHeight,map.getBoundingClientRect().toJSON()]''')
  if w<1000:
   assert p.evaluate('map.classList.contains("overview")');assert p.evaluate('''()=>[...map.querySelectorAll('.overview-dot')].every(e=>{const r=e.getBoundingClientRect();return r.width>=8.8&&getComputedStyle(e.parentNode).pointerEvents==='none'})''')
   assert p.evaluate('''()=>{let a=$('focus').getBoundingClientRect(),b=$('focus').parentNode.getBoundingClientRect();return a.left>=b.left&&a.right<=b.right}''')
  p.screenshot(path=f'mobile122-fit-{w}.png')
  p.locator('#focus').click();assert p.evaluate('zoom>=1&&!map.classList.contains("overview")&&checkpoint(g)===before')
  assert p.evaluate('''()=>{let [x,y]=xy(sel.q,sel.r);return x*zoom>=scroll.scrollLeft&&x*zoom<=scroll.scrollLeft+scroll.clientWidth&&y*zoom>=scroll.scrollTop&&y*zoom<=scroll.scrollTop+scroll.clientHeight}''')
  if w<800:
   assert p.evaluate('''()=>{let a=document.querySelector('.quick-actions'),c=document.querySelector('.quick-confirm'),r=$('quick').getBoundingClientRect();a.scrollLeft=0;let b=c.getBoundingClientRect();if(b.right>r.right||b.left<r.left||a.getBoundingClientRect().right>b.left)return false;a.scrollLeft=a.scrollWidth;return c.getBoundingClientRect().left===b.left&&a.scrollLeft>0}''')
  p.screenshot(path=f'mobile122-focus-{w}.png')
  p.evaluate('''()=>{let a=[...order.ranges.walk.values()].flat().find(x=>x.steps>0);order.select(a.q,a.r,'walk',a.face);render()}''');assert p.evaluate('!!order.preview')
  if w<800:p.locator('#quick [data-quick-id="undo"]').click()
  else:p.locator('#undo').click()
  assert p.evaluate('order.preview===null&&checkpoint(g)===before');assert not errors,errors
  print(f'PASS {w}x{h}: true fit, overview markers, focus, pinned movement confirmation, preview/undo without state mutation',flush=True);p.close()
 b.close()
