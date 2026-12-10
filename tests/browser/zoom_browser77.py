from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path('battletech-v128.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844),(320,740)]:
  p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.evaluate('''()=>{let store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}''');p.set_content(html);p.locator('#begin').click();p.wait_for_selector('#confirmMove')
  assert p.evaluate('''()=>{zoomTo(1.5);scroll.scrollLeft=400;scroll.scrollTop=180;let r=scroll.getBoundingClientRect(),x=Math.min(90,scroll.clientWidth/3),y=Math.min(70,scroll.clientHeight/3),cx=r.left+scroll.clientLeft+x,cy=r.top+scroll.clientTop+y,old=mapAnchor(x,y);scroll.dispatchEvent(new WheelEvent('wheel',{ctrlKey:true,deltaY:-80,clientX:cx,clientY:cy,cancelable:true}));let n=mapAnchor(x,y);return Math.abs(n.x-old.x)<1&&Math.abs(n.y-old.y)<1}'''), 'wheel anchor drift'
  assert p.evaluate('''()=>{zoomTo(1.5);scroll.scrollLeft=400;scroll.scrollTop=180;let r=scroll.getBoundingClientRect(),x=Math.min(100,scroll.clientWidth/3),y=Math.min(70,scroll.clientHeight/3),cx=r.left+scroll.clientLeft+x,cy=r.top+scroll.clientTop+y,old=mapAnchor(x,y);const evt=(name,mid,dist)=>{let e=new Event(name,{cancelable:true});Object.defineProperty(e,'touches',{value:[{clientX:cx+mid-dist/2,clientY:cy},{clientX:cx+mid+dist/2,clientY:cy}]});scroll.dispatchEvent(e)};evt('touchstart',0,50);evt('touchmove',18,75);let n=mapAnchor(x+18,y);if(Math.abs(n.x-old.x)>1||Math.abs(n.y-old.y)>1||Math.abs(zoom-2.25)>.001)return false;scroll.dispatchEvent(new Event('touchcancel'));let z=zoom;evt('touchmove',18,100);return z===zoom}'''), 'pinch anchor/cancel drift'
  assert p.evaluate('''()=>{let x=new Game([4,4,4]);x.first='P';x.queue=phaseQueue(x.units,'P');while(x.phase==='move')x.commitMove(x.movementOrder(x.pending(x.queue[0])[0]));x.commitFire(x.pending('P')[0],null,[]);return checkpoint(restoreCheckpoint(checkpoint(x)))===checkpoint(x)}''')
  p.locator('#focus').click();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors;print(f'PASS {w}x{h}: cursor zoom, translating pinch anchor, cancellation, neutral fire checkpoint and focus',flush=True);p.close()
 b.close()
