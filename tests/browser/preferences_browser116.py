from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{window.prefStore=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>prefStore.get(k)??null,setItem:(k,v)=>prefStore.set(k,String(v)),removeItem:k=>prefStore.delete(k)}})}''');p.set_content(html);p.locator('#begin').click()
  p.locator('#visualQuick').click();p.locator('[data-visual=hybrid]').click();assert p.evaluate('localStorage.getItem(VISUAL_PREF_KEY)')=='hybrid';assert p.locator('.mech-portrait').count()==1
  assert p.evaluate('loadVisualStyle()')=='hybrid';p.evaluate('localStorage.setItem(VISUAL_PREF_KEY,"malformed")');assert p.evaluate('loadVisualStyle()')=='tactical';p.evaluate('localStorage.setItem(VISUAL_PREF_KEY,"hybrid")');raw=p.evaluate('localStorage.getItem(SAVE_KEY)');assert raw
  q=b.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000);q.on('pageerror',lambda e:errors.append(str(e)));q.evaluate('''raw=>{let s=new Map([['bt-tactical-checkpoint-v1',raw],['bt-tactical-visual-style-v1','hybrid']]);Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>s.get(k)??null,setItem:(k,v)=>s.set(k,String(v)),removeItem:k=>s.delete(k)}})}''',raw);q.set_content(html);q.locator('#resumeBattle').click();assert q.evaluate('visualStyle')=='hybrid';assert q.locator('.mech-portrait').count()==1
  q.evaluate('''()=>{g=new Game([4,4,4]);let a=g.units[0],b=g.units[3],c=g.units[4];for(let h of g.tiles.values())Object.assign(h,{terrain:'clear',elevation:0});for(let u of g.units)if(u!==a&&u!==b&&u!==c)u.dead=true;Object.assign(a,{q:5,r:5,face:0});Object.assign(b,{q:10,r:5,face:3});Object.assign(c,{q:13,r:5,face:3});g.first='P';g.queue=phaseQueue(g.units,'P');setUnit(a);render();}''');q.locator('[data-overlay=damage]').click();assert q.locator('#overlayTarget').input_value()=='E0';q.evaluate('g.units[3].dead=true;render()');assert q.locator('#overlayTarget').input_value()=='E1';assert q.locator('.tactical-cell').count()>0
  assert q.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors;print(f'PASS {w}x{h}: style persistence across fresh document, invalid preference fallback, retargeting destroyed enemy',flush=True);p.close();q.close()
 b.close()
