from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  p.evaluate('''()=>{for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}g.first='P';g.phase='physical';g.queue=['P','E','P','E','P','E'];for(let [i,a] of g.alive('P').entries())Object.assign(a,{q:4,r:4+i,face:0,physicalDone:false,mode:"hold",steps:0,heat:0,prone:false,firedLocations:[],torsoTwist:0});for(let [i,a] of g.alive('E').entries())Object.assign(a,{q:5,r:4+i,face:3,physicalDone:false,mode:"hold",steps:0,heat:0,prone:false,firedLocations:[],torsoTwist:0});for(let i=0;i<3;i++){g.commitPhysical(g.units[i],i===0?['LA:E0']:[]);g.commitPhysical(g.units[i+3],[]);}Math.random=()=>0.4;g.resolvePhysicalPhase();setUnit(g.units[0]);render();}''')
  p.locator('#openBattleLog').click();p.locator('#battleLogSearch').fill('punch location 3');text=p.locator('#battleLogEntries').inner_text();assert 'left arm; punch location 3 → CT' in text,(text,p.evaluate('g.log'));assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#closeBattleLog').click();assert not errors,errors
  print(f'PASS {w}x{h}: physical location dice searchable, no overflow or errors',flush=True);p.close()
 b.close()
