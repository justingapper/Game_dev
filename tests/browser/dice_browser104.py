from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);p.locator('#count').select_option('3');p.locator('.pick').evaluate_all('(els)=>els.forEach(e=>e.value="4")');p.locator('#begin').click()
  p.evaluate('''()=>{let a=g.units[0];for(let h of g.tiles.values()){h.terrain='clear';h.elevation=0;}g.phase='heat';for(let u of g.units)Object.assign(u,{mode:'hold',steps:0,added:0,heat:0});a.heat=19+a.cool;a.ammo.forEach(x=>x.n=1);let rs=[12,3,12,12,7],ds=[2];g.finishRound({roll:()=>{if(!rs.length)throw Error('unexpected 2d6');return rs.shift()},die:()=>{if(!ds.length)throw Error('unexpected d6');return ds.shift()}});if(rs.length||ds.length||a.ammo[1].n!==0||a.ammo[0].n!==1)throw Error('incorrect dice or selection');setUnit(a);render();}''')
  p.locator('#openBattleLog').click();p.locator('#battleLogSearch').fill('heat ammunition');text=p.locator('#battleLogEntries').inner_text();assert 'heat ammunition check 3/4: failed' in text and 'tie-break d6 2: selected LRM10 bin 2' in text,text;assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#closeBattleLog').click();assert not errors,errors
  print(f'PASS {w}x{h}: actual heat ammunition check and tie-break searchable, no overflow or errors',flush=True);p.close()
 b.close()
