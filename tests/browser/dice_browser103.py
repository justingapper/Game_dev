from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  p.evaluate('''()=>{let a=g.units[0];for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}g.phase='heat';for(let u of g.units)Object.assign(u,{mode:'hold',steps:0,added:0,heat:0});a.heat=18+a.cool;let rs=[6];g.finishRound({roll:()=>{if(!rs.length)throw Error('unexpected dice');return rs.shift()},die:()=>{throw Error('unexpected d6')}});if(rs.length)throw Error('unused dice');setUnit(a);render();}''')
  p.locator('#openBattleLog').click();p.locator('#battleLogSearch').fill('shutdown avoidance check');assert 'reactor shutdown avoidance check 6/6: passed' in p.locator('#battleLogEntries').inner_text();p.locator('#closeBattleLog').click()
  p.evaluate('''()=>{let a=g.units[0],b=g.units[3];beginDamagePhase(b);b.slots[5][0].hit=true;let rs=[8],ds=[1,1,1,5];criticalCheck(b,5,{roll:()=>rs.shift(),die:()=>ds.shift()});if(rs.length||ds.length)throw Error('unused dice');g.log.unshift(...b.events.splice(0).reverse().map(e=>b.name+': '+e));render();}''')
  p.locator('#openBattleLog').click();p.locator('#battleLogSearch').fill('critical slot');text=p.locator('#battleLogEntries').inner_text();assert 'slot d6 1 (reroll)' in text and 'slot d6 5 (selected)' in text,text;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#closeBattleLog').click();assert not errors,errors
  print(f'PASS {w}x{h}: heat avoidance and critical dice searchable, no overflow or errors',flush=True);p.close()
 b.close()
