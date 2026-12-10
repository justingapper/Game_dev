export const dirs=[[1,0],[0,1],[-1,1],[-1,0],[0,-1],[1,-1]];
export const key=(q,r)=>`${q},${r}`;
export const distance=(a,b)=>Math.max(Math.abs(a.q-b.q),Math.abs(a.r-b.r),Math.abs(a.q+a.r-b.q-b.r));
export function odds(n){let hits=0;for(let a=1;a<=6;a++)for(let b=1;b<=6;b++)hits+=+(a+b>=n);return hits/36;}
// AGoAC fixed skill-5 pilot; shared by terrain routing and actual PSRs.
export function pilotTargetNumber(u,extra=0){return 5+extra+3*(u.gyroHits||0)+(u.legHits||[]).reduce((n,h,i)=>n+(!u.st[i+6]?5:h.reduce((s,x)=>s+(x==='Hip'?2:1),0)),0);}
export function heatEffects(h){return {mp:Math.min(5,Math.floor(Math.max(0,h)/5)),attack:h>=24?4:h>=17?3:h>=13?2:h>=8?1:0,shutdown:h>=30?13:h>=26?10:h>=22?8:h>=18?6:h>=14?4:0,ammo:h>=28?8:h>=23?6:h>=19?4:0};}
export function immobile(u){return !!(u.dead||u.shutdown||u.unconscious||u.st?.slice(4,8).length===4&&u.st.slice(4,8).every(n=>n===0));}
// A hip overrides earlier same-leg PSR modifiers, not persistent actuator MP losses.
// Leg destruction supersedes that leg’s actuator penalties; only surviving leg
// actuator damage and heat can reduce its remaining one Walking MP.
export function movement(u){let hips=(u.legHits||[]).filter(h=>h.includes('Hip')).length,act=[0,1].reduce((n,i)=>n+(u.st&&u.st[i+6]===0?0:new Set([...(u.legHits?.[i]||[]),...(u.slots?.[i+6]||[]).filter(s=>s?.hit&&['Upper Leg Actuator','Lower Leg Actuator','Foot Actuator'].includes(s.label)).map(s=>s.label)].filter(h=>h!=='Hip')).size),0),missing=u.st?Number(!u.st[6])+Number(!u.st[7]):0;let base=hips>=2?0:hips===1?Math.ceil(u.walk/2):u.walk;let walk=Math.max(0,(missing===2?0:missing===1?1:base)-act-heatEffects(u.heat).mp),run=missing?0:Math.ceil(walk*1.5),jump=missing===2?0:u.jump;if(immobile(u))return {walk:0,run:0,jump:0};if(u.gyroHits>=2)return {walk:Math.min(1,walk),run:0,jump:0};if(u.prone)jump=0;let spent=u.standSpent||0;return {walk:u.standMode==='run'?0:Math.max(0,walk-spent),run:u.standMode==='walk'?0:Math.max(0,run-spent),jump:u.standMode?0:jump};}
export function moveHeat(mode,steps=0){return ({hold:0,walk:1,run:2,jump:Math.max(3,steps)})[mode];}
export function targetModifier(steps,jump=false){return (steps>=25?6:steps>=18?5:steps>=10?4:steps>=7?3:steps>=5?2:steps>=3?1:0)+Number(jump);}
// AGoAC pp. 37–39: depth-one water submerges only leg sinks while standing.
export function coolingCapacity(u,tile){let base=u.cool||0;if(tile?.terrain!=='water')return base;let depth=terrainDepth(tile);if(depth<1)return base;let submerged=depth>=2||u.prone?base:(u.slots||[]).slice(6,8).flat().filter(s=>s?.label==='Heat Sink'&&!s.hit).length;return base+Math.min(6,base,submerged);}
export function heatBreakdown(u,mode='hold',steps=0,weaponHeat=0,tile){let movementHeat=moveHeat(mode,steps),standing=u.standHeat||0,engine=u.shutdown?0:5*(u.engineHits||0),cooling=coolingCapacity(u,tile);return {initial:u.heat,movement:movementHeat,standing,weapons:weaponHeat,engine,cooling,water:cooling-(u.cool||0),end:Math.max(0,u.heat+movementHeat+standing+weaponHeat+engine-cooling)};}
export function projectedHeat(u,mode='hold',steps=0,weaponHeat=0,tile){return heatBreakdown(u,mode,steps,weaponHeat,tile).end;}
// Preview the final posture, without committing position or assuming successful PSRs.
export function movementHeatForecast(u,p,tiles){let posture=p?.drop?{...u,prone:true}:u,tile=tiles.get(key(p?.q??u.q,p?.r??u.r)),mode=p&&(p.cost>0||u.freeFacing)?p.mode:u.standMode||'hold';return heatBreakdown(posture,mode,p&&(p.cost>0||u.freeFacing)?p.steps:0,0,tile);}
// The board's water depth is also a negative ground level on the current map.
export const terrainDepth=h=>h?.terrain==='water'?(h.depth??Math.max(0,-(h.elevation||0))):0;
export function terrainPSR(h){let d=terrainDepth(h);return d?{reason:"water entry",mod:d===1?-1:d>=3?1:0}:h?.terrain==="rubble"?{reason:"rubble entry",mod:0}:null;}
const groundCost=h=>["woods","rough","rubble"].includes(h.terrain)?1:h.terrain==="heavy"?2:terrainDepth(h)>=2?3:terrainDepth(h)===1?1:0;
export const terrainLevel=h=>h?.terrain==='water'?-terrainDepth(h):(h?.elevation??0);
// Saves must describe one ground level, not contradictory water depth and elevation.
export function validTerrainLevel(h){return Number.isSafeInteger(h?.elevation)&&(h.terrain==='water'?h.elevation<=0&&(h.depth===undefined||Number.isSafeInteger(h.depth)&&h.depth===-h.elevation):h.depth===undefined||h.depth===0);}
export function availableJump(u,tile){let n=movement(u).jump,d=terrainDepth(tile);if(d>=2||d&&u.prone)return 0;if(d===1)n-= (u.slots||[]).slice(6,8).flat().filter(s=>s?.label==='Jump Jet'&&!s.hit).length;return Math.max(0,n);}
// Last continuous forward/backward segment determines TMM (AGoAC p.16).
export function segmentSteps(previous,sign){return previous.sign&&previous.sign!==sign?1:previous.steps+1;}
export function paths(u,tiles,occupied=new Set(),mode='walk',friendly=new Set(),terrainSuccess=null,reserve=0){
 const mp=movement(u),max=mode==='jump'?availableJump(u,tiles.get(key(u.q,u.r))):Math.max(0,mp[mode]-reserve),minimumBudget=max||(mode==='run'&&u.st&&Boolean(u.st[6])!==Boolean(u.st[7])?mp.walk:0),out=new Map(),start={q:u.q,r:u.r,face:u.face,cost:0,steps:0,sign:0,path:[],mode};
 if(immobile(u)||u.standMode&&u.standMode!==mode)return out;
 if(mode==='jump'){
  if(!max)return out;
  // Visit only hexes along shortest routes. Overflight ignores units and woods,
  // but the ground level may not exceed starting level + available Jumping MP.
  const ceiling=terrainLevel(tiles.get(key(u.q,u.r)))+max,front=[start],seen=new Set([key(u.q,u.r)]);
  out.set(key(u.q,u.r),Array.from({length:6},(_,i)=>({...start,face:(u.face+i)%6,cost:1})));
  for(let i=0;i<front.length;i++){let p=front[i];if(p.cost>=max)continue;for(let i=0;i<6;i++){let [dq,dr]=dirs[(u.face+i)%6],q=p.q+dq,r=p.r+dr,k=key(q,r),h=tiles.get(k),d=p.cost+1;if(!h||seen.has(k)||distance(u,h)!==d||terrainLevel(h)>ceiling)continue;seen.add(k);let next={...start,q,r,cost:d,steps:d,path:[...p.path,h]};front.push(next);if(!occupied.has(k))out.set(k,Array.from({length:6},(_,i)=>({...next,face:(u.face+i)%6})));}}
  return out;
 }
 const todo=u.freeFacing&&!u.prone?Array.from({length:6},(_,i)=>({...start,face:(u.face+i)%6})): [start],seen=new Set();while(todo.length){todo.sort((a,b)=>terrainSuccess?((b.survival??1)-(a.survival??1)||a.cost-b.cost):a.cost-b.cost);const p=todo.shift(),id=`${key(p.q,p.r)},${p.face}${terrainSuccess?','+p.cost:''}`;if(seen.has(id))continue;seen.add(id);const k=key(p.q,p.r);if(!occupied.has(k)){if(!out.has(k))out.set(k,[]);if(!terrainSuccess||!out.get(k).some(x=>x.face===p.face)){let {survival,...result}=p;out.get(k).push(result);}}if(p.cost>=max)continue;
 for(const turn of [-1,1])todo.push({...p,face:(p.face+turn+6)%6,cost:p.cost+1});
 if(u.prone||u.gyroHits>=2)continue;
 for(const sign of mode==='walk'?[1,-1]:[1]){const d=dirs[p.face],q=p.q+d[0]*sign,r=p.r+d[1]*sign,h=tiles.get(key(q,r)),from=tiles.get(k);if(!h||occupied.has(key(q,r))&&(!friendly.has(key(q,r))||terrainPSR(h)))continue;const elevation=Math.abs(terrainLevel(h)-terrainLevel(from)),depth=terrainDepth(h);if(elevation>2||sign<0&&elevation||depth&&mode==='run')continue;const cost=p.cost+1+groundCost(h)+elevation,steps=segmentSteps(p,sign);if(cost<=max)todo.push({...p,q,r,cost,sign,steps,...(terrainSuccess?{survival:(p.survival??1)*terrainSuccess(h)}:{}),path:[...p.path,{q,r,face:p.face,steps,sign}]});}
 }
 // Minimum movement (AGoAC p.11): a single forward running hex, no other MP expenditure.
 if(!reserve&&mode==='run'&&minimumBudget>0&&!u.prone&&!(u.gyroHits>=2)&&!u.standSpent&&!u.standMode){
  const [dq,dr]=dirs[u.face],q=u.q+dq,r=u.r+dr,k=key(q,r),h=tiles.get(k),from=tiles.get(key(u.q,u.r));
  if(h&&!occupied.has(k)&&Math.abs(terrainLevel(h)-terrainLevel(from))<=2){
   const depth=terrainDepth(h),normalCost=1+groundCost(h)+Math.abs(terrainLevel(h)-terrainLevel(from));
   if(depth||normalCost>max){const p={...start,q,r,cost:minimumBudget,steps:1,sign:1,minimum:true,normalCost,path:[{q,r,face:u.face,steps:1,sign:1}]};out.set(k,[...(out.get(k)||[]).filter(x=>x.face!==u.face),p]);}
  }
 }return out;
}
// Bind a preview (including an empty hold) to the activation and posture
// in which it was created. A stand attempt or next round invalidates it.
export function movementActivation(u){return JSON.stringify([u.round,u.q,u.r,u.face,!!u.prone,!!u.freeFacing,u.standSpent||0,u.standMode||null,u.standHeat||0,!!u.dead,!!u.shutdown,!!u.unconscious,movement(u)]);}
export class MoveOrder{constructor(u,tiles,occupied,friendly=new Set(),terrainSuccess=h=>{let hazard=terrainPSR(h);return hazard?odds(pilotTargetNumber(u,hazard.mod)):1;}){this.unit=u;this.terrainSuccess=terrainSuccess;this.tiles=tiles;this.occupied=occupied;this.friendly=friendly;this.alternates={};this.activation=movementActivation(u);this.ranges=Object.fromEntries(['walk','run','jump'].map(m=>[m,paths(u,tiles,occupied,m,friendly)]));this.preview=null;this.committed=false;} select(q,r,mode,face,route){if(this.committed)throw Error('Already committed');if(route!==undefined&&!['avoid','avoid-reserved'].includes(route))return false;const options=(route?this.alternateRange(mode,route==='avoid-reserved'?1:0):this.ranges[mode])?.get(key(q,r));const p=face===undefined?options?.[0]:options?.find(x=>x.face===face);if(!p)return false;this.preview={...p,path:p.path.map(h=>({...h})),...(route?{route}: {})};return true;}
 // Optional safer route: maximize probability of passing all terrain checks.
 // Track distinct MP budgets at each state to preserve reachability.
 alternateRange(mode,reserve=0){if(!['walk','run'].includes(mode))return null;return this.alternates[`${mode}:${reserve}`]??=paths(this.unit,this.tiles,this.occupied,mode,this.friendly,this.terrainSuccess,reserve);}
 alternative(){let p=this.preview;if(!p||p.minimum||!['walk','run'].includes(p.mode))return null;let normal=this.ranges[p.mode].get(key(p.q,p.r))?.find(x=>x.face===p.face),budget=movement(this.unit)[p.mode]-Number(!!p.drop);if(!normal||normal.minimum||normal.cost>budget)return null;if(p.route)return normal;if(!normal.path.some(h=>terrainPSR(this.tiles.get(key(h.q,h.r)))))return null;let find=reserve=>this.alternateRange(p.mode,reserve).get(key(p.q,p.r))?.find(x=>x.face===p.face),alt=find(0),route='avoid',survival=x=>x.path.reduce((v,h)=>v*this.terrainSuccess(this.tiles.get(key(h.q,h.r))),1);if(p.drop&&alt?.cost>budget){alt=find(1);route='avoid-reserved';}if(!alt||alt.minimum||alt.cost>budget||survival(alt)<=survival(normal)+1e-12)return null;return {...alt,route};}
 // Rotate a draft atomically. Preserve a requested safer route and prone drop.
 // A facing with insufficient MP for the full draft is not selectable.
 turn(delta,mode){if(this.committed||![-1,1].includes(delta))return false;let prior=this.preview,at=prior||this.unit,drop=!!prior?.drop,route=prior?.route;for(let i=1;i<6;i++){let face=(at.face+delta*i+6)%6;if(!this.select(at.q,at.r,mode,face,route))continue;if(drop&&!this.toggleDrop(mode)){if(route!=='avoid'||!this.select(at.q,at.r,mode,face,'avoid-reserved')||!this.toggleDrop(mode)){this.preview=prior;continue;}}return true;}this.preview=prior;return false;}
 toggleRoute(){let p=this.preview,alt=this.alternative();if(!alt||this.committed)return false;if(!this.select(p.q,p.r,p.mode,p.face,alt.route)||p.drop&&!this.toggleDrop(p.mode)){this.preview=p;return false;}return true;} canDrop(mode){if(this.committed||this.unit.prone||immobile(this.unit)||!['walk','run'].includes(mode))return false;let p=this.preview;if(p&&(p.mode!==mode||p.minimum))return false;return (p?.cost||0)+(p?.drop?0:1)<=movement(this.unit)[mode]&&movement(this.unit)[mode]>0;}
 toggleDrop(mode){if(this.committed)return false;if(this.preview?.drop){let {drop,...p}=this.preview;this.preview={...p,cost:p.cost-1};return true;}if(!this.canDrop(mode))return false;if(!this.preview&&!this.select(this.unit.q,this.unit.r,mode,this.unit.face))return false;this.preview={...this.preview,cost:this.preview.cost+1,drop:true};return true;}
 // Rebuild a stored route against current legal ranges. Never silently change a route.
 restorePreview(p){if(this.committed)return false;this.preview=null;if(!p)return true;if(!this.select(p.q,p.r,p.mode,p.face,p.route)||p.drop&&!this.toggleDrop(p.mode)||JSON.stringify(this.preview)!==JSON.stringify(p)){this.preview=null;return false;}return true;}
 undo(){if(this.committed)return false;this.preview=null;return true;} confirm(){if(this.committed)throw Error('Already committed');const p=this.preview;this.committed=true;if(p&&(p.cost>0||this.unit.freeFacing))Object.assign(this.unit,{q:p.q,r:p.r,face:p.face,steps:p.steps,mode:p.mode});else Object.assign(this.unit,{steps:0,mode:this.unit.standMode||'hold'});return p;}}

// UI planning only: mirror the map click handler's walk-first, run-fallback selection.
export function tacticalRangeEntries(order,mode){
 const ranges=order.ranges;
 if(mode!=='walk')return ranges[mode]??new Map();
 return new Map([...ranges.run,...ranges.walk]);
}
