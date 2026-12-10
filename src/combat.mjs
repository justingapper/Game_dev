import {pilotTargetNumber,distance,dirs,heatEffects,targetModifier,odds,moveHeat,immobile,movement,key,projectedHeat,coolingCapacity,terrainPSR,terrainDepth,terrainLevel} from './engine.mjs';
import {catalog,structure,weapons} from './catalog.mjs';
import {printedSlots} from './slots.mjs';
export const loc=['H','CT','LT','RT','LA','RA','LL','RL'];
export const d6=()=>1+Math.floor(Math.random()*6),roll=()=>d6()+d6();
export function makeUnit(n,side,i,q,r){let [name,tons,walk,jump,cool,armor,rear,bv,load,ammo,page]=catalog[n];let u={id:side+i,name,tons,walk,jump,cool,armor:[...armor],rear:[0,...rear,0,0,0,0],st:[...structure[tons]],bv,page,q,r,side,i,face:side==='P'?0:3,heat:0,steps:0,mode:'hold',shutdown:false,voluntaryShutdownRound:null,restartAttemptRound:null,dead:false,engineHits:0,weap:load.split(' ').map((x,j)=>{let [w,l,b]=x.split(':');return {w,l,b:!!b,j,broken:false}}),ammo:ammo?ammo.split(' ').map(x=>{let [w,l,n]=x.split(':');return {w,l,n:+n}}):[]};u.slots=makeSlots(n,u);u.events=[];u.pilotWounds=0;u.prone=false;u.unconscious=false;u.round=0;u.standHeat=0;u.standSpent=0;u.supportArm="LA";u.sensorHits=0;u.gyroHits=0;u.lifeSupportHits=0;u.legHits=[[],[]];return u;}
export function heading(a,b){let best=0,v=-Infinity;let x=b.q-a.q,y=b.r-a.r;for(let i=0;i<6;i++){let [q,r]=dirs[i],dot=x*q+y*r+(x*r+y*q)/2;if(dot>v){best=i;v=dot}}return best;}
// Firing arcs use exact 60-degree rays, not the nearest hexside. Positive rotation is clockwise.
export function firingArc(a,b,facing=a.face){let q=b.q-a.q,r=b.r-a.r;for(let i=0;i<(facing+6)%6;i++)[q,r]=[q+r,-q];if(!q&&!r)return null;if(q>=0&&q+r>=0)return 'front';if(r>0&&q+r>=0)return 'right';if(r<0&&q>=0)return 'left';return 'rear';}
// AGoAC p.15: reversal is a construction capability, not gained by damage.
// Orientation 2 encodes reversed arms; torso and leg arcs remain straight.
export function canReverseArms(u){return !!u.slots&&!u.prone&&!immobile(u)&&u.slots.slice(4,6).every(row=>!row.some(s=>s&&['Lower Arm Actuator','Hand Actuator'].includes(s.label)))&&u.st.slice(4,6).some(Boolean);}
export function validOrientation(u,tw){return tw===2?canReverseArms(u):[-1,0,1].includes(tw)&&(!(u.prone||immobile(u))||tw===0);}
export function orientations(u){return u.prone||immobile(u)?[0]:canReverseArms(u)?[0,-1,1,2]:[0,-1,1];}
export function weaponArc(a,b,w,tw=0){if(tw===2&&['LA','RA'].includes(w.l))return canReverseArms(a)&&firingArc(a,b)==='rear';let leg=['LL','RL'].includes(w.l),arc=firingArc(a,b,a.face+(leg||tw===2?0:tw));return w.b?arc==='rear':arc==='front'||w.l==='LA'&&arc==='left'||w.l==='RA'&&arc==='right';}
// Incoming hit zones cross hex edges, not the outgoing firing-arc rays (AGoAC p. 22).
// On an exact vertex, use the already-selected LOS path's neighboring hex.
export function attackZone(a,b,path=null){let q=a.q-b.q,r=a.r-b.r,dots=dirs.map(([x,y])=>2*q*x+2*r*y+q*y+r*x),max=Math.max(...dots),choices=dots.map((d,i)=>d===max?i:-1).filter(i=>i>=0);let f=choices[0];if(choices.length>1&&path){for(let j=path.length-1;j>=0;j--){let [x,y]=path[j],k=dirs.findIndex(([dx,dy])=>b.q+dx===x&&b.r+dy===y);if(choices.includes(k)){f=k;break;}}}let rel=(f-b.face+6)%6;return rel===3?'rear':rel===2?'right':rel===4?'left':'front';}
// AGoAC pp. 13–14, 17, 19. Axial hex cells are intersections of three strips.
// Cache relative geometry; terrain and posture are evaluated anew each call.
const traceCache=new Map(),losLocks=new WeakMap(),fireGeometryOrigins=new WeakMap();
// Geometry is scoped to the current 34×16 battlefield, with a small margin for test maps.
const safeHex=h=>Number.isSafeInteger(h?.q)&&Number.isSafeInteger(h?.r);
const onBoard=(h,tiles)=>safeHex(h)&&tiles.has(key(h.q,h.r));
export function linePaths(a,b){if(!safeHex(a)||!safeHex(b)||distance(a,b)>64)throw RangeError("Invalid or excessive LOS coordinates");let dq=b.q-a.q,dr=b.r-a.r,k=key(dq,dr),cached=traceCache.get(k);if(!cached){let left=[],right=[],eps=1e-9;for(let q=Math.min(0,dq)-1;q<=Math.max(0,dq)+1;q++)for(let r=Math.min(0,dr)-1;r<=Math.max(0,dr)+1;r++){if(q===0&&r===0||q===dq&&r===dr)continue;let lo=0,hi=1,edge=false,valid=true;for(let [x,y] of [[2,1],[1,2],[1,-1]]){let v=x*dq+y*dr,c=x*q+y*r;if(!v){if(Math.abs(c)>1){valid=false;break;}if(Math.abs(c)===1)edge=true;}else{let u=(c-1)/v,w=(c+1)/v;lo=Math.max(lo,Math.min(u,w));hi=Math.min(hi,Math.max(u,w));}}if(!valid||lo>hi+eps)continue;let h={q,r,t:lo},side=dq*r-dr*q;if(!edge||side>=0)left.push(h);if(!edge||side<=0)right.push(h);}let sort=(a,b)=>a.t-b.t||a.q-b.q||a.r-b.r;left.sort(sort);right.sort(sort);cached=[left,right];if(JSON.stringify(left)===JSON.stringify(right))cached=[left];traceCache.set(k,cached);}return cached.map(path=>path.map(h=>[a.q+h.q,a.r+h.r]));}
export function line(a,b){return linePaths(a,b)[0];}
export function waterDepth(h){return h?.terrain==='water'?(h.depth??Math.max(0,-(h.elevation||0))):0;}
export function groundLevel(h){return terrainLevel(h);}
export function submerged(u,h){return waterDepth(h)>=(u.prone?1:2);}
export function losLevel(u,h){return groundLevel(h)+(u.prone?1:2);}
function woodsPoints(h){return h?.terrain==='woods'?1:h?.terrain==='heavy'?2:0;}
function evaluateLOS(a,b,tiles,path){let from=tiles.get(key(a.q,a.r)),to=tiles.get(key(b.q,b.r)),al=losLevel(a,from),bl=losLevel(b,to),woods=0,partial=!b.prone&&waterDepth(to)===1,reason=null;let targetWoods=woodsPoints(to);if(!from||!to)reason='Endpoint outside battlefield';else if(submerged(a,from)||submerged(b,to))reason='Fully submerged Mech';for(let [q,r] of path){if(reason)break;let h=tiles.get(key(q,r));if(!h)continue;let lev=groundLevel(h),adjA=distance(a,{q,r})===1,adjB=distance(b,{q,r})===1,intervenes=z=>z>=al&&z>=bl||adjA&&z>=al||adjB&&z>=bl;if(intervenes(lev)){reason=h.terrain==='water'?'Intervening water':'Intervening elevation';break;}let w=woodsPoints(h);if(w&&intervenes(lev+2))woods+=w;if(adjB&&!b.prone&&!h.bridge&&lev===groundLevel(to)+1&&al<=bl)partial=true;}if(!reason&&woods>=3)reason='Intervening woods';return {blocked:!!reason,reason,woods,targetWoods,partial,modifier:reason?99:woods+targetWoods+Number(partial),path};}
// The first actual firing declaration locks the defender's chosen path for both directions.
// Before a declaration, preview the defender-optimal choice; ties use stable coordinate order.
function pairKey(a,b){return [key(a.q,a.r),key(b.q,b.r)].sort().join('|');}
function pathKey(p){return p.map(([q,r])=>key(q,r)).sort().join('|');}
export function clearLOSLocks(tiles){losLocks.delete(tiles);}
// Expose both legal geometric traces, with stable IDs independent of direction.
export function losCandidates(a,b,tiles){if(!onBoard(a,tiles)||!onBoard(b,tiles))return [{blocked:true,reason:"Endpoint outside battlefield",woods:0,targetWoods:0,partial:false,modifier:99,path:[],id:""}];return linePaths(a,b).map(p=>({...evaluateLOS(a,b,tiles,p),id:pathKey(p)})).sort((x,y)=>y.modifier-x.modifier||Number(y.partial)-Number(x.partial)||x.id.localeCompare(y.id));}
export function losDetails(a,b,tiles){let candidates=losCandidates(a,b,tiles),locked=onBoard(a,tiles)&&onBoard(b,tiles)?losLocks.get(tiles)?.get(pairKey(a,b)):undefined;if(locked!==undefined){let c=candidates.find(c=>c.id===locked);if(c)return {...c,split:candidates.length>1,locked:true};}return {...candidates[0],split:candidates.length>1,locked:false};}
// Movement-phase enquiry is hypothetical and must not lock a firing path.
export function movementLOSPreview(a,b,tiles,p=null){
 if(!a||!b||a.dead||b.dead||a.side===b.side)return null;
 const from={...a,...(p?{q:p.q,r:p.r,face:p.face,prone:!!(a.prone||p.drop)}:{}),mode:p&&(p.cost>0||a.freeFacing)?p.mode:a.standMode||'hold',steps:p&&(p.cost>0||a.freeFacing)?p.steps:0};
 if(!tiles.has(key(from.q,from.r))||!tiles.has(key(b.q,b.r))||!distance(from,b))return null;
 const paths=losCandidates(from,b,tiles).map(o=>({...o,zone:attackZone(from,b,o.path)}));
 return {from,to:b,distance:distance(from,b),paths};
}
// Refresh hypothetical geometry before using it. The forecast may outlive a
// target's movement or a terrain edit; keep stable path order when possible.
export function refreshMovementGeometry(info,tiles){
 if(!info)return null;const {from,to}=info;
 if(!from||!to||from.dead||to.dead||from.side===to.side||!onBoard(from,tiles)||!onBoard(to,tiles)||!distance(from,to))return null;
 const fresh=losCandidates(from,to,tiles).map(p=>({...p,zone:attackZone(from,to,p.path)})),byId=new Map(fresh.map(p=>[p.id,p]));
 const ids=Array.isArray(info.paths)?info.paths.map(p=>p?.id):[];
 const paths=ids.length===fresh.length&&new Set(ids).size===ids.length&&ids.every(id=>byId.has(id))?ids.map(id=>byId.get(id)):fresh;
 return {...info,from,to,distance:distance(from,to),paths};
}
// Reverse the exact hypothetical path rather than independently picking a
// defender-optimal path. Preserve the opponent's current movement state.
export function movementThreatPreview(info,tiles){
 info=refreshMovementGeometry(info,tiles);if(!info)return null;
 const from=info.to,to=info.from;
 const paths=info.paths.map(p=>{const path=p.path.slice().reverse();return {...evaluateLOS(from,to,tiles,path),id:p.id,zone:attackZone(from,to,path)};});
 return {from,to,paths,distance:info.distance};
}
// Read-only single-mount estimates for each possible defender-selected LOS path.
// Never combine estimates into a salvo: orientations and ammunition may conflict.
// A prone Mech must use one supporting arm for the whole salvo. Forecast the
// alternate arm only when both arms exist; never change the live Mech.
export function movementSupportOptions(info){
 if(!info)return [];
 const a=info.from;
 return a.prone&&a.st[4]&&a.st[5]?[a.supportArm,a.supportArm==='LA'?'RA':'LA']:[a.supportArm];
}
export function movementShotForecast(info,tiles){
 info=refreshMovementGeometry(info,tiles);if(!info)return [];
 const {from,to,paths}=info;
 return paths.map(path=>{
  const geometry=prepareFireGeometry(from,to,tiles,path.id);
  return from.weap.map(w=>{
   const choices=orientations(from).map(tw=>({tw,...shotDetails(from,to,w,tiles,tw,null,false,geometry)}));
   const best=choices.reduce((a,b)=>b.tn<a.tn?b:a);
   return {j:w.j,w:w.w,l:w.l,best,probability:odds(best.tn),choices};
  });
 });
}
export function lockLOS(a,b,tiles,choice){let info=losDetails(a,b,tiles);if(choice!==undefined){let c=losCandidates(a,b,tiles).find(x=>x.id===choice);if(!info.split||!c||info.locked&&info.id!==choice)throw Error('Invalid or already locked LOS path');info={...c,split:true,locked:info.locked};}if(info.split&&!info.locked){let m=losLocks.get(tiles);if(!m){m=new Map();losLocks.set(tiles,m);}m.set(pairKey(a,b),info.id);}return info;}
// A speculative AI LOS evaluation never leaves a persistent lock.
export function withLOSPath(a,b,tiles,id,fn){let before=losDetails(a,b,tiles);if(before.locked)throw Error('Cannot preview a locked LOS');lockLOS(a,b,tiles,id);try{return fn();}finally{losLocks.get(tiles)?.delete(pairKey(a,b));}}
export function cover(a,b,tiles){return losDetails(a,b,tiles).modifier;}
// Single source of truth for the GATOR target number and its UI explanation.
// AGoAC p.21: aimed attacks are non-missile attacks against immobile targets.
export function aimLocations(a,b,w,tiles,geometry){if(!a||!b||a===b||a.side===b.side||!w||!weapons[w.w]||weapons[w.w][7]||!immobile(b)||b.dead||!onBoard(a,tiles)||!onBoard(b,tiles))return [];geometry=currentFireGeometry(a,b,tiles,geometry);let info=geometry?.info??losDetails(a,b,tiles);return info.blocked?[]:loc.filter((_,i)=>!info.partial||i<6);}
export function shotDetails(a,b,w,tiles,tw=0,aim=null,ammoReserved=false,geometry){
 const fail=reason=>({tn:99,reason,mods:[],raw:null});
 if(!a||!b||!w||!weapons[w.w])return fail('No valid target or weapon');
 if(a===b||a.side===b.side||b.dead)return fail('No living enemy target');
 if(!onBoard(a,tiles)||!onBoard(b,tiles))return fail('Endpoint outside battlefield');
 let v=weapons[w.w],d=distance(a,b),leg=['LL','RL'].includes(w.l);
 if(!validOrientation(a,tw))return fail('Invalid torso/arm orientation');
 if(immobile(a))return fail('Attacker immobile');
 if(a.prone&&(!['LA','RA'].includes(a.supportArm)||!a.st[4]||!a.st[5]||w.l===a.supportArm||leg))return fail('Prone firing restriction');
 if(a.sensorHits>=2)return fail('Sensors destroyed');
 if(w.broken||a.st[loc.indexOf(w.l)]<=0)return fail('Weapon destroyed');
 if(!d)return fail('Same hex');
 if(d>v[6])return fail('Beyond maximum range');
 if(!weaponArc(a,b,w,tw))return fail('Outside firing arc');
 if(!ammoReserved&&(v[7]||w.w.startsWith('AC')||w.w==='MG')&&!a.ammo.some(x=>x.w===w.w&&x.n>0))return fail('No ammunition');
 geometry=currentFireGeometry(a,b,tiles,geometry);
 let info=geometry?.info??losDetails(a,b,tiles);
 if(info.blocked)return fail('LOS blocked: '+info.reason);
 if(aim!==null&&!aimLocations(a,b,w,tiles,geometry).includes(aim))return fail('Illegal aimed location');
 if(leg&&(waterDepth(tiles.get(key(a.q,a.r)))===1||(geometry?.reversePartial??evaluateLOS(b,a,tiles,info.path.slice().reverse()).partial)))return fail('Leg weapon obstructed');
 let mods=[['Gunnery',4],['Attacker movement',({hold:0,walk:1,run:2,jump:3}[a.mode]||0)],['Target movement',targetModifier(b.steps,false)],['Target jumped',Number(b.mode==='jump')],['Target immobile',immobile(b)&&aim!=='H'?-4:0],['Aimed head',aim==='H'?3:0],['Attacker prone',a.prone?2:0],['Target prone',b.prone?(d===1?-2:1):0],['Heat',heatEffects(a.heat).attack],['Sensor damage',a.sensorHits?2:0],['Arm damage',armPenalty(a,w)],['Intervening woods',info.woods],['Target woods',info.targetWoods],['Partial cover',aim===null?Number(info.partial):0],[d<=v[4]?'Short range':d<=v[5]?'Medium range':'Long range',d<=v[4]?0:d<=v[5]?2:4],['Minimum range',v[3]&&d<=v[3]?v[3]-d+1:0]];
 let raw=mods.reduce((sum,m)=>sum+m[1],0);return {tn:Math.max(2,raw),raw,mods,reason:raw>12?'Target number exceeds 12':null};
}
// Immutable geometry snapshot for one synchronous, speculative AI evaluation.
// Facing of the attacker and its movement mode cannot change LOS; target facing
// affects the hit table. Never retain this snapshot across committed actions.
// Prepared snapshots may be shared by speculative attackers at the same position.
// Reject a snapshot if its board, endpoint, posture, target facing or LOS lock changed.
// Explicit alternate-path forecasts also use registered, freshly evaluated geometry.
function geometryLock(a,b,tiles){const locks=losLocks.get(tiles);return locks&&onBoard(a,tiles)&&onBoard(b,tiles)?locks.get(pairKey(a,b)):undefined;}
function fireGeometryOrigin(a,b,tiles){return [tiles,a?.q,a?.r,!!a?.prone,b?.q,b?.r,!!b?.prone,b?.face,geometryLock(a,b,tiles)];}
// Both split paths matter: a change on the unused path can change the defender's
// preferred trace. Capture the terrain values, not just mutable tile references.
function fireTerrainSnapshot(a,b,tiles){
 if(!onBoard(a,tiles)||!onBoard(b,tiles))return [];
 const keys=new Set([key(a.q,a.r),key(b.q,b.r)]);
 for(const path of linePaths(a,b))for(const [q,r] of path)keys.add(key(q,r));
 return Array.from(keys,k=>{let h=tiles.get(k);return [k,!!h,h?.terrain,h?.elevation,h?.depth,!!h?.bridge];});
}
function fireTerrainMatches(tiles,entries){for(let i=0;i<entries.length;i++){const e=entries[i],h=tiles.get(e[0]);if(!!h!==e[1]||h?.terrain!==e[2]||!Object.is(h?.elevation,e[3])||!Object.is(h?.depth,e[4])||!!h?.bridge!==e[5])return false;}return true;}
export function currentFireGeometry(a,b,tiles,g){let saved=g&&fireGeometryOrigins.get(g);if(!saved)return undefined;const o=saved.origin;if(o[0]!==tiles||!Object.is(o[1],a?.q)||!Object.is(o[2],a?.r)||o[3]!==!!a?.prone||!Object.is(o[4],b?.q)||!Object.is(o[5],b?.r)||o[6]!==!!b?.prone||!Object.is(o[7],b?.face)||o[8]!==geometryLock(a,b,tiles))return undefined;
 // Invalid endpoint snapshots have no terrain dependencies; inserting an
 // endpoint must not leave a formerly invalid shot permanently blocked.
 if(!saved.terrain.length&&onBoard(a,tiles)&&onBoard(b,tiles))return undefined;
 return fireTerrainMatches(tiles,saved.terrain)?g:undefined;}
export function prepareFireGeometry(a,b,tiles,pathId){let info=losDetails(a,b,tiles);if(pathId!==undefined){let candidate=losCandidates(a,b,tiles).find(c=>c.id===pathId);if(!candidate)throw Error('Invalid forecast LOS path');info={...candidate,split:info.split,locked:info.locked&&info.id===pathId};}let valid=onBoard(a,tiles)&&onBoard(b,tiles),zone=valid?attackZone(a,b,info.path):null,row=valid?table[zone==='rear'?'front':zone]:[],g={info,zone,reversePartial:valid&&evaluateLOS(b,a,tiles,info.path.slice().reverse()).partial,legProbability:row.reduce((s,i,j)=>s+(i>=6?6-Math.abs(5-j):0),0)/36};for(const hex of info.path)Object.freeze(hex);Object.freeze(info.path);Object.freeze(info);Object.freeze(g);fireGeometryOrigins.set(g,{origin:fireGeometryOrigin(a,b,tiles),terrain:fireTerrainSnapshot(a,b,tiles)});return g;}
export function shotNumber(a,b,w,tiles,tw=0,aim=null,geometry){return shotDetails(a,b,w,tiles,tw,aim,false,geometry).tn;}
// Validate the complete salvo before changing game state or locking LOS.
export function validateSalvo(a,b,ws,tiles,tw=0,aims={}){
 if(!validOrientation(a,tw))throw Error('Invalid weapon orientation');
 if(!Array.isArray(ws)||new Set(ws).size!==ws.length)throw Error('Duplicate or invalid weapon selection');
 if(!aims||typeof aims!=='object'||Array.isArray(aims)||Object.keys(aims).some(j=>!ws.includes(Number(j))||String(Number(j))!==j||!loc.includes(aims[j])))throw Error('Invalid aimed declarations');
 if(!ws.length)return true;
 if(!b||b===a||b.dead||b.side===a.side)throw Error('Invalid enemy target');
 let remaining={};for(let bin of a.ammo)remaining[bin.w]=(remaining[bin.w]||0)+bin.n;
 for(let j of ws){let w=a.weap[j];if(!Number.isInteger(j)||!w||w.j!==j)throw Error('Invalid weapon index');let d=shotDetails(a,b,w,tiles,tw,aims[j]??null);if(d.tn>12)throw Error('Illegal weapon declaration: '+d.reason);if(weapons[w.w][7]||w.w.startsWith('AC')||w.w==='MG'){if(!(remaining[w.w]>0))throw Error('Insufficient ammunition for salvo');remaining[w.w]--;}}
 return true;
}
// AGoAC p.22: choose ammunition bins and expend shots at declaration.
// Move an already-selected weapon one place in the damage resolution sequence.
// Returns a fresh array; neither the salvo nor its ammunition choices are mutated.
export function reorderSalvo(ws,j,delta){if(!Array.isArray(ws)||new Set(ws).size!==ws.length||!ws.every(Number.isInteger)||![-1,1].includes(delta))throw Error('Invalid salvo order');let i=ws.indexOf(j),k=i+delta,out=[...ws];if(i>=0&&k>=0&&k<out.length)[out[i],out[k]]=[out[k],out[i]];return out;}
export function needsAmmo(w){return !!(weapons[w.w][7]||w.w.startsWith('AC')||w.w==='MG');}
export function planAmmo(a,ws,choices={}){
 if(!choices||typeof choices!=='object'||Array.isArray(choices))throw Error('Invalid ammo bin choices');
 let left=a.ammo.map(x=>x.n),plan={};
 for(let [j,i] of Object.entries(choices)){let w=a.weap[j];if(String(Number(j))!==j||!ws.includes(Number(j))||!w||!needsAmmo(w)||!Number.isInteger(i)||a.ammo[i]?.w!==w.w||!(left[i]>0))throw Error('Invalid or exhausted ammo bin');plan[j]=i;left[i]--;}
 for(let j of ws){let w=a.weap[j];if(!needsAmmo(w)||Object.hasOwn(plan,j))continue;let i=a.ammo.findIndex((b,i)=>b.w===w.w&&left[i]>0);if(i<0)throw Error('Insufficient ammunition for salvo');plan[j]=i;left[i]--;}
 return plan;
}
// AGoAC p.17: one primary target; choose a forward target if any exists.
// A twisted torso and leg-mounted weapons can have different forward arcs.
// The planner is pure; commitment and resolution share the same modifiers.
export function splitFireModifier(a,b,primary,tw=0){return b.id===primary?0:splitFireForward(a,b,tw)?1:2;}
export function splitFireForward(a,b,tw=0){return firingArc(a,b,a.face+(tw===2?0:tw))==='front'||(a.weap.some(w=>['LL','RL'].includes(w.l))&&firingArc(a,b)==='front');}
export function planSplitSalvo(a,groups,primary,tiles,tw=0,choices={}){
 if(!validOrientation(a,tw)||!Array.isArray(groups)||groups.length<2)throw Error('Invalid split salvo');
 const ids=new Set(),hexes=new Set(),all=[];
 for(const {b,ws,aims={}} of groups){
  if(!b||typeof b.id!=='string'||ids.has(b.id)||hexes.has(key(b.q,b.r))||!Array.isArray(ws)||!ws.length)throw Error('Invalid or duplicate target group');
  ids.add(b.id);hexes.add(key(b.q,b.r));validateSalvo(a,b,ws,tiles,tw,aims);all.push(...ws);
 }
 if(new Set(all).size!==all.length)throw Error('Weapon assigned to multiple targets');
 const main=groups.find(x=>x.b.id===primary);if(!main)throw Error('Missing primary target');
 if(groups.some(x=>splitFireForward(a,x.b,tw))&&!splitFireForward(a,main.b,tw))throw Error('Primary target must be in forward arc');
 const ammoBins=planAmmo(a,all,choices);
 const planned=groups.map(({b,ws,aims={}})=>{
  const modifier=splitFireModifier(a,b,primary,tw);
  return {id:b.id,modifier,shots:ws.map(j=>{const d=shotDetails(a,b,a.weap[j],tiles,tw,aims[j]??null,true);const raw=d.raw+modifier,tn=Math.max(2,raw);if(tn>12)throw Error('Split-fire target number exceeds 12');return {j,tn,raw,mods:[...d.mods,['Secondary target',modifier]],ammoBin:ammoBins[j]??null};})};
 });
 return {primary,groups:planned,ammoBins,heat:all.reduce((sum,j)=>sum+weapons[a.weap[j].w][2],0)};
}
function armPenalty(u,w){if(w.l!=='LA'&&w.l!=='RA')return 0;let row=u.slots?.[loc.indexOf(w.l)]||[];if(row.some(s=>s?.hit&&s.label==='Shoulder'))return 4;return row.filter(s=>s?.hit&&['Upper Arm Actuator','Lower Arm Actuator'].includes(s.label)).length;}
export function bestTwist(a,b,tiles){return orientations(a).sort((x,y)=>a.weap.reduce((s,w)=>s+(odds(shotNumber(a,b,w,tiles,y))-odds(shotNumber(a,b,w,tiles,x)))*weapons[w.w][1]*(weapons[w.w][7]||1),0))[0];}
export const table={front:[1,5,5,7,3,1,2,6,4,4,0],right:[3,7,5,5,7,3,1,2,4,6,0],left:[2,6,4,4,6,2,1,3,5,7,0]};
// Slot names/order transcribed directly from AGoAC record sheets, p. 2–16.
const slotSize={LL:2,PPC:3,AC5:4,AC20:10,LRM10:2,LRM15:3,LRM20:5,SRM6:2};
// Fail closed on mismatched catalog/critical records. A silently unmapped weapon
// would otherwise be fireable but immune to critical-slot damage.
function makeSlots(n,u){const rows=printedSlots[n];if(!rows)return null;
 const fail=label=>{throw Error('Critical slot mismatch '+u.name+' '+label);};
 const usedW=new Set(),usedA=new Set(),equipment=new Set(Object.values(weapons).flatMap(w=>[w[0].toLowerCase(),(w[0]+' (R)').toLowerCase()]));
 if(rows.length!==8||rows.some((row,i)=>row.length!==([0,6,7].includes(i)?6:12)))fail('location dimensions');
 const mapped=rows.map((row,i)=>{let pending=null;const slots=row.map(label=>{
  if(pending&&pending.label!==label)fail('truncated '+pending.label+' at '+loc[i]);
  if(label==='Roll Again')return null;let s={label,hit:false};let m=label.match(/^Ammo \((.+)\) (\d+)$/);
  if(m){let a=u.ammo.findIndex((a,j)=>!usedA.has(j)&&a.l===loc[i]&&weapons[a.w][0].toLowerCase()===m[1].toLowerCase()&&a.n===+m[2]);if(a<0)fail(label);usedA.add(a);s.ammo=a;return s;}
  if(pending){s.weapon=pending.j;if(--pending.left===0)pending=null;return s;}
  let w=u.weap.findIndex((w,j)=>!usedW.has(j)&&w.l===loc[i]&&(weapons[w.w][0]+(w.b?' (R)':'')).toLowerCase()===label.toLowerCase());
  if(w>=0){usedW.add(w);s.weapon=w;let left=(slotSize[u.weap[w].w]||1)-1;if(left)pending={label,j:w,left};}
  else if(equipment.has(label.toLowerCase()))fail('unmapped '+label+' at '+loc[i]);
  return s;
 });if(pending)fail('truncated '+pending.label+' at '+loc[i]);return slots;});
 if(usedW.size!==u.weap.length||usedA.size!==u.ammo.length)fail('missing weapon or ammunition mount');
 return mapped;
}
export const transferLocation=i=>i===4||i===6?2:i===5||i===7?3:i===2||i===3?1:null;
export function beginDamagePhase(u){u.critStart=u.slots?.map(row=>row.some(s=>s&&!s.hit));u.events=[];u.phaseDamage=0;u.phasePSR=0;u.phaseAutoFall=false;u.phaseLegHits=[[],[]];}
function note(u,s){(u.events??=[]).push(s);}
export const consciousnessTN=[0,3,5,7,10,11,13];
export function wound(u,n,dice={roll,die:d6}){for(let j=0;j<n&&!u.dead;j++){u.pilotWounds=(u.pilotWounds||0)+1;note(u,`pilot wound ${u.pilotWounds}/6`);if(u.pilotWounds>=6){u.dead=true;break;}if(!u.unconscious){let tn=consciousnessTN[u.pilotWounds],r=dice.roll();note(u,`pilot consciousness check ${r}/${tn}: ${r>=tn?'passed':'failed'}`);if(r<tn){u.unconscious=true;u.unconsciousRound=u.round;note(u,`pilot unconscious (${r}/${tn})`);}}}}
export function recoverPilot(u,dice={roll,die:d6}){if(u.dead||!u.unconscious||u.round<=u.unconsciousRound)return false;let tn=consciousnessTN[u.pilotWounds],r=dice.roll();note(u,`pilot recovery check ${r}/${tn}: ${r>=tn?'passed':'failed'}`);if(r>=tn){u.unconscious=false;note(u,`pilot regains consciousness (${r}/${tn})`);return true;}return false;}
function disableSlot(u,i,s){if(s.hit)return;s.hit=true;if(s.weapon!==undefined)u.weap[s.weapon].broken=true;switch(s.label){case 'Heat Sink':u.cool=Math.max(0,u.cool-1);break;case 'Jump Jet':u.jump=Math.max(0,u.jump-1);break;}}
// AGoAC pp. 32, 34: armor remaining on a location destroyed through internal
// damage counts toward the phase PSR. A blown-off limb (including an arm
// detached by torso destruction) retains its armor/structure, so does not.
function destroyLocation(u,i,structureDestroyed=false){if(structureDestroyed){let lost=u.armor[i]+u.rear[i];if(lost){u.phaseDamage=(u.phaseDamage||0)+lost;note(u,`${loc[i]} destroyed: ${lost} remaining armor lost (counts toward phase damage)`);}}if(i>=6)u.phaseAutoFall=true;u.st[i]=u.armor[i]=u.rear[i]=0;for(const s of u.slots?.[i]||[])if(s){disableSlot(u,i,s);if(s.ammo!==undefined)u.ammo[s.ammo].n=0;}u.weap.filter(w=>w.l===loc[i]).forEach(w=>w.broken=true);u.ammo.filter(w=>w.l===loc[i]).forEach(w=>w.n=0);if(i===0||i===1)u.dead=true;else if(i===2||i===3){const arm=i===2?4:5;if(u.st[arm]>0)destroyLocation(u,arm);}note(u,`${loc[i]} destroyed`);}
// Official six-slot block selection and reroll of inapplicable slots.
function chooseSlot(row,die,trace){const eligible=row.filter(s=>s&&!s.hit);if(!eligible.length)return null;const blocks=[row.slice(0,6),row.slice(6,12)].filter(b=>b.some(s=>s&&!s.hit));for(let attempt=0;attempt<1000;attempt++){const group=blocks.length===2?die():null;const block=group===null?blocks[0]:blocks[group<=3?0:1];const r=die(),s=block[r-1],valid=!!(s&&!s.hit);trace?.(group,r,block===blocks[0]&&row.slice(0,6).some(x=>x&&!x.hit)?1:2,valid);if(valid)return s;}throw Error('Critical dice did not select an applicable slot');}
function explosion(u,i,bin,dice){let a=u.ammo[bin],w=weapons[a.w],damage=a.n*w[1]*(w[7]||1);a.n=0;if(!damage)return;note(u,`${a.w} ammunition explosion: ${damage} internal damage`);wound(u,2,dice);damageAt(u,i,damage,false,dice,true);}
export function criticalCheck(u,i,dice={roll,die:d6},destroyed=false){if(!u.slots||u.dead)return;let n=dice.roll();note(u,`${loc[i]} critical check 2D6 ${n}: ${n<8?'no critical':n===12?'3 hits or location loss':n>=10?'2 hits':'1 hit'}`);if(n<8)return;let count=n===12?3:n>=10?2:1;
// Transfer only if no valid slot existed at the start of the phase, not if exhausted this phase.
if(!destroyed){while(i!==null&&u.critStart?.[i]===false){let next=transferLocation(i);note(u,`critical transfer ${loc[i]} → ${next===null?'none':loc[next]}`);i=next;}if(i===null)return;if(n===12&&(i===0||i>=4)){destroyLocation(u,i);return;}}
for(let j=0;j<count&&!u.dead;j++){let s=chooseSlot(u.slots[i],dice.die,(group,r,block,valid)=>note(u,`${loc[i]} critical slot: ${group===null?'only eligible block':'block d6 '+group} → block ${block}, slot d6 ${r} (${valid?'selected':'reroll'})`));if(!s){note(u,`${loc[i]} remaining criticals lost: no eligible slot`);break;}disableSlot(u,i,s);if(destroyed&&s.ammo===undefined)continue;note(u,`${loc[i]} critical: ${s.label}`);if(s.ammo!==undefined){explosion(u,i,s.ammo,dice);continue;}switch(s.label){case 'Fusion Engine':u.engineHits++;if(u.engineHits>=3)u.dead=true;break;case 'Cockpit':u.dead=true;break;case 'Sensors':u.sensorHits++;break;case 'Gyro':if(u.gyroHits<2){u.gyroHits++;if(u.gyroHits===2)u.phaseAutoFall=true;else u.phasePSR=(u.phasePSR||0)+1;}break;case 'Life Support':u.lifeSupportHits++;break;case 'Hip':case 'Upper Leg Actuator':case 'Lower Leg Actuator':case 'Foot Actuator':if(i>=6){let hits=u.legHits[i-6];let current=(u.phaseLegHits??=[[],[]])[i-6];if(s.label==='Hip'){hits.length=0;hits.push(...current);}hits.push(s.label);current.push(s.label);u.phasePSR=(u.phasePSR||0)+1;}break;}}}
export function damageAt(u,i,d,rear=false,dice={roll,die:d6},internal=false,tac=false){if(d<=0||u.dead)return;if(!u.critStart)beginDamagePhase(u);let first=i;if(tac){while(i!==null&&u.st[i]===0)i=transferLocation(i);if(i!==null)criticalCheck(u,i,dice);i=first;}
if(first===0&&u.st[0]>0)wound(u,1,dice);
while(d>0&&!u.dead&&i!==null){if(u.st[i]===0){i=transferLocation(i);continue;}let ar=rear&&i>=1&&i<=3?u.rear:u.armor;if(!internal){let n=Math.min(d,ar[i]);ar[i]-=n;d-=n;u.phaseDamage=(u.phaseDamage||0)+n;}let n=Math.min(d,u.st[i]);u.st[i]-=n;d-=n;u.phaseDamage=(u.phaseDamage||0)+n;if(n){if(u.st[i]===0){if(u.ammo.some(a=>a.l===loc[i]&&a.n>0))criticalCheck(u,i,dice,true);destroyLocation(u,i,true);}else criticalCheck(u,i,dice);}if(!d)break;i=transferLocation(i);}}
export function legHitProbability(a,b,tiles){let zone=attackZone(a,b,tiles?losDetails(a,b,tiles).path:null),row=table[zone==='rear'?'front':zone];return row.reduce((s,i,j)=>s+(i>=6?6-Math.abs(5-j):0),0)/36;}
export function applyDamage(a,b,d,hit=roll(),dice={roll,die:d6},partial=false,zone=attackZone(a,b)){if(b.dead)return 'destroyed';let i=table[zone==='rear'?'front':zone][hit-2];if(partial&&i>=6)return 'cover absorbs '+d+' damage';damageAt(b,i,d,zone==='rear',dice,false,hit===2);return loc[i];}
export const cluster={2:[1,1,1,1,1,1,2,2,2,2,2],4:[1,2,2,2,2,3,3,3,3,4,4],5:[1,2,2,3,3,3,3,4,4,5,5],6:[2,2,3,3,4,4,4,5,5,6,6],10:[3,3,4,6,6,6,6,8,8,10,10],15:[5,5,6,9,9,9,9,12,12,15,15],20:[6,6,9,12,12,12,12,16,16,20,20]};
// AGoAC p.30: resolve the successful attacks in a controller-selected order.
// Preview rolls use a private copy of any legacy, unreserved ammo; no heat,
// ammunition, damage counters or events are changed until actual resolution.
export function fireOrders(orders,tiles,rollDice=roll,preview=false){
 // Speculation uses a private copy of LOS locks, so reciprocal legacy orders
 // see the same first-declaration path as actual resolution, without leaking it.
 const prior=losLocks.get(tiles);if(preview)losLocks.set(tiles,new Map(prior));
 try {return collectFireOrders(orders,tiles,rollDice,preview);}finally{if(preview){if(prior)losLocks.set(tiles,prior);else losLocks.delete(tiles);}}
}
// Expand only at the roll boundary: one activation, one ammo reservation and
// one chosen weapon order, but independent target geometry per mount.
export function expandWeaponOrders(orders){return orders.flatMap(o=>o.targets?o.ws.map(j=>({...o,b:o.targets[j],ws:[j],secondaryModifier:splitFireModifier(o.a,o.targets[j],o.b.id,o.tw)})):[o]);}
function collectFireOrders(orders,tiles,rollDice,preview){orders=expandWeaponOrders(orders);let attacks=[];if(!preview)for(let u of new Set(orders.flatMap(o=>[o.a,o.b]).filter(Boolean)))beginDamagePhase(u);let shadow=new Map();for(let {a,b,ws,tw,aims={},ammoBins,secondaryModifier=0} of orders){if(!b||a.dead)continue;let attacker=a;if(preview&&ammoBins===undefined){if(!shadow.has(a))shadow.set(a,{...a,ammo:a.ammo.map(x=>({...x}))});attacker=shadow.get(a);}let info=ws.length?lockLOS(a,b,tiles):losDetails(a,b,tiles),partial=info.partial,zone=attackZone(a,b,info.path);for(let j of ws){let w=a.weap[j],v=weapons[w.w],aim=aims[j]??null,details=shotDetails(attacker,b,w,tiles,tw,aim,ammoBins!==undefined&&Object.hasOwn(ammoBins,j)),tn=details.tn>12?details.tn:Math.max(2,details.raw+secondaryModifier);if(tn>12)continue;if(ammoBins===undefined){let bin=attacker.ammo.find(x=>x.w===w.w&&x.n>0);if(bin)bin.n--;}if(!preview)a.added=(a.added||0)+v[2];let r=rollDice(),clusterRoll=r>=tn&&v[7]?rollDice():null;attacks.push({a,b,w,v,tn,r,partial,zone,aim,clusterRoll,...(secondaryModifier?{secondaryModifier}:{}),hits:r<tn?0:clusterRoll!==null?cluster[v[7]][clusterRoll-2]:1});}}return attacks;}
// Replay the exact dice tape; never fall back to fresh randomness on reload.
export function weaponDiceTape(values){if(!Array.isArray(values)||values.some(r=>!Number.isInteger(r)||r<2||r>12))throw Error('Invalid weapon dice tape');let i=0;return {roll:()=>{if(i>=values.length)throw Error('Incomplete weapon dice tape');return values[i++];},done:()=>{if(i!==values.length)throw Error('Unused weapon dice');}};}
export function validWeaponRollOrder(attacks,order){return Array.isArray(order)&&order.length===attacks.length&&new Set(order).size===order.length&&order.every((j,i)=>Number.isInteger(j)&&j>=0&&j<attacks.length&&(j===i||attacks[i].a.side==='P'&&attacks[j].a===attacks[i].a&&attacks[i].hits>0&&attacks[j].hits>0));}
// Side and unit number distinguish mirrored and duplicate chassis.
export function unitLabel(u){return `${u.side==='P'?'Blue':'Red'} ${u.i+1} ${u.name}`;}
export function visualState(u){return {q:u.q,r:u.r,face:u.face,prone:!!u.prone,dead:!!u.dead,shutdown:!!u.shutdown,unconscious:!!u.unconscious};}
export function resolveAttack(x,dice={roll,die:d6}){
 let {a,b,w,v,r,tn,hits,partial,zone,aim=null}=x;let label=`${unitLabel(a)} → ${unitLabel(b)}: ${v[0]}${aim?` (aim ${aim})`:""}`;
 x.before=visualState(b);let pre=b.phaseDamage||0,prePSR=b.phasePSR||0,preAuto=b.phaseAutoFall;
 x.effects=[];x.appliedDamage=0;x.causesPSR=false;
 if(r<tn){x.after=visualState(b);return `${label} misses (${r}/${tn})`;}
 let damage=v[1]*hits,locations=[],absorbed=0,discarded=0,rollTrace=[];
 // Record the dice actually consumed by each hit group, not extra random rolls.
 const hit=d=>{let l,trace=[],hitRoll;const locationRoll=()=>{let n=dice.roll();trace.push(`location ${n}`);return n;};if(aim!==null&&!b.dead){let ar=dice.roll();trace.push(`aim ${ar}`);if(ar>=6&&ar<=8){let i=loc.indexOf(aim);damageAt(b,i,d,zone==='rear',dice);l=aim;trace.push(`aimed ${aim}`);}else{hitRoll=locationRoll();let row=table[zone==='rear'?'front':zone];while(partial&&row[hitRoll-2]>=6){trace.push('covered leg reroll');hitRoll=locationRoll();}l=applyDamage(a,b,d,hitRoll,dice,false,zone);}}else l=applyDamage(a,b,d,locationRoll(),dice,partial,zone);if(l.startsWith('cover absorbs'))absorbed+=d;else if(l==='destroyed')discarded+=d;else locations.push(l);rollTrace.push(`${d} dmg: ${trace.join(', ')} → ${l}`);};
 if(w.w.startsWith('LRM')){for(let n=damage;n>0;n-=5)hit(Math.min(5,n));}else if(w.w.startsWith('SRM')){for(let n=0;n<hits;n++)hit(2);}else hit(damage);
 x.effects=(b.events||[]).splice(0);x.appliedDamage=(b.phaseDamage||0)-pre;x.causesPSR=(b.phasePSR||0)>prePSR||(!preAuto&&b.phaseAutoFall);x.after=visualState(b);
 if(!x.before.dead&&x.after.dead)x.effects.push('Mech destroyed');
 return `${label} · hit ${r}/${tn}${x.clusterRoll!=null?` · cluster ${x.clusterRoll}: ${hits}/${v[7]} missiles`:""} · ${damage} potential damage, ${x.appliedDamage} applied (including secondary damage) · ${locations.join(', ')||'no damage location'} · ${rollTrace.join(" | ")}${absorbed?' · cover absorbs '+absorbed:''}${discarded?' · '+discarded+' ignored: target already destroyed':''}${x.effects.length?' · '+x.effects.join('; '):''}`;
}
// AGoAC pp. 38–39: controller chooses between equally destructive ammo types;
// within that type use the fullest bin, with a random tie-break for equal loads.
export function heatAmmoTypes(u){let bins=u.ammo.filter(a=>a.n>0),value=a=>weapons[a.w][1]*(weapons[a.w][7]||1),max=Math.max(...bins.map(value));return [...new Set(bins.filter(a=>value(a)===max).map(a=>a.w))];}
export function heatAmmoBin(u,die=d6,type=null,trace=null){let types=heatAmmoTypes(u);if(!types.length)return null;if(type!==null&&!types.includes(type))throw Error('Ineligible heat ammunition type');
 // Automatic controller policy: minimize explosion damage among eligible types.
 type??=types.reduce((a,b)=>Math.max(...u.ammo.filter(x=>x.w===a).map(x=>x.n))<=Math.max(...u.ammo.filter(x=>x.w===b).map(x=>x.n))?a:b);
 let bins=u.ammo.map((a,i)=>({...a,i})).filter(a=>a.w===type&&a.n>0),shots=Math.max(...bins.map(a=>a.n));bins=bins.filter(a=>a.n===shots);if(bins.length===1){trace?.(`heat ammunition selection: ${type}, ${shots} shots, bin ${bins[0].i+1} (${bins[0].l}), no tie-break`);return bins[0].i;}let limit=6-6%bins.length;for(let j=0;j<1000;j++){let r=die();if(r<=limit){let b=bins[(r-1)%bins.length];trace?.(`heat ammunition tie-break d6 ${r}: selected ${type} bin ${b.i+1} (${b.l}), ${shots} shots`);return b.i;}trace?.(`heat ammunition tie-break d6 ${r}: reroll (${bins.length} tied bins)`);}throw Error('Ammo tie-break dice exhausted');}
// AGoAC pp. 33, 44: damaged life support injures the pilot at the END
// of the Heat Phase. A shutdown fall or explosion can disable it during
// that same phase. Inspect current damage, not the pre-shutdown forecast.
function finishHeatLifeSupport(u,dice){if(u.dead||!u.lifeSupportHits||u.heat<15)return;let n=u.heat>=26?2:1;note(u,`damaged life support: heat ${u.heat}, ${n} pilot wound${n===1?'':'s'}`);wound(u,n,dice);}
export function finishHeatAmmo(u,tiles,dice={roll,die:d6},type=null){if(u.dead||!heatAmmoTypes(u).length)throw Error("No eligible heat ammunition");let bin=heatAmmoBin(u,dice.die,type,s=>note(u,s)),i=loc.indexOf(u.ammo[bin].l),slot=u.slots?.[i]?.find(s=>s?.ammo===bin);if(slot)disableSlot(u,i,slot);explosion(u,i,bin,dice);if(tiles&&!u.dead)finishDamagePSR(u,tiles,dice);finishHeatLifeSupport(u,dice);}
// AGoAC p.38: pure reactor decision shared by resolution and forecast.
export function heatReactorForecast(u,h){let tn=heatEffects(h).shutdown;if(u.voluntaryShutdownRound!=null)return {action:'stay-off',tn:0};if(!tn)return {action:u.shutdown?'restart-auto':'stay-on',tn:0};if(tn>12||u.unconscious)return {action:u.shutdown?'stay-off':'shutdown-auto',tn:0};return {action:u.shutdown?'restart-roll':'avoid-roll',tn};}
const heatCheckPercent=tn=>(odds(tn)*100).toFixed(1);
export function heatRisk(u,h,tile){let e=heatEffects(h),p=heatReactorForecast(u,h),parts=[];switch(p.action){case 'stay-off':parts.push(u.voluntaryShutdownRound!=null?'Voluntary shutdown persists; restart is an End Phase action':'Reactor remains shut down');break;case 'restart-auto':parts.push('Automatic reactor restart below 14 heat');break;case 'shutdown-auto':parts.push(u.unconscious?'Automatic shutdown: unconscious pilot cannot override':'Automatic shutdown');break;case 'restart-roll':parts.push('Reactor restart requires '+p.tn+'+ ('+heatCheckPercent(p.tn)+'% success)');break;case 'avoid-roll':parts.push('Shutdown avoidance '+p.tn+'+ ('+heatCheckPercent(p.tn)+'% success)');break;}
 if(e.ammo&&u.ammo.some(a=>a.n>0))parts.push('Ammo explosion avoidance '+e.ammo+'+ ('+heatCheckPercent(e.ammo)+'% success)');if(u.lifeSupportHits&&h>=15)parts.push('Life support damage: '+(h>=26?2:1)+' pilot wound(s)');if(u.lifeSupportHits&&submerged(u,tile))parts.push('Submerged damaged life support: 1 additional pilot wound in End Phase');if(e.mp||e.attack)parts.push('Next turn if heat remains: −'+e.mp+' Walking MP, +'+e.attack+' weapon TN (not physical attacks)');return parts.join(' • ')||'No projected heat penalties or shutdown/ammunition checks.';}
export function endHeat(u,tiles=null,dice={roll,die:d6},interactive=false){
 if(u.dead)return;let was=u.shutdown,tile=tiles?.get(key(u.q,u.r)),cool=coolingCapacity(u,tile);u.heat=projectedHeat(u,u.mode,u.steps,u.added||0,tile);u.added=0;u.standHeat=0;
 // Keep the pre-shutdown life estimate in saved pending metadata for v0.68 compatibility.
 let e=heatEffects(u.heat),life=u.lifeSupportHits&&u.heat>=15?(u.heat>=26?2:1):0;
 beginDamagePhase(u);if(cool>u.cool)note(u,`water cooling: +${cool-u.cool} heat dissipated`);
 // Below 14 a heat-shutdown reactor restarts automatically, even if unconscious.
 // Voluntary shutdown persists until the controller elects to restart in a subsequent End Phase.
 let reactor=heatReactorForecast(u,u.heat);
 let shutdownRoll=reactor.tn?dice.roll():null;
 if(shutdownRoll!==null)note(u,`reactor ${was?'restart':'shutdown avoidance'} check ${shutdownRoll}/${reactor.tn}: ${shutdownRoll>=reactor.tn?'passed':'failed'}`);
 u.shutdown=["stay-off","shutdown-auto"].includes(reactor.action)||reactor.tn>0&&shutdownRoll<reactor.tn;
 if(u.shutdown&&!was){note(u,`reactor shutdown${shutdownRoll===null?'':` (${shutdownRoll}/${e.shutdown})`}`);if(tiles&&!u.prone){let tn=pilotTN(u,3),r=u.unconscious?0:dice.roll();if(r<tn){note(u,`shutdown PSR failed (${u.unconscious?'automatic':r}/${tn})`);fall(u,tiles,tn,dice);}else note(u,`shutdown PSR passed (${r}/${tn})`);}}else if(was&&!u.shutdown)note(u,'reactor restarted');
 if(!u.dead&&e.ammo&&u.ammo.some(a=>a.n>0)){let r=dice.roll();note(u,`heat ammunition check ${r}/${e.ammo}: ${r>=e.ammo?'passed':'failed'}`);if(r<e.ammo){let types=heatAmmoTypes(u);if(interactive&&types.length>1)return {types,life,roll:r,tn:e.ammo};finishHeatAmmo(u,tiles,dice);return;}}
 finishHeatLifeSupport(u,dice);
}

// AGoAC p.38: voluntary shutdown/restart is an End Phase choice, not a movement action.
export function powerAction(u,round){
 if(u.dead||u.unconscious)return null;
 if(!u.shutdown)return u.restartAttemptRound===round?null:{action:'shutdown',enabled:true,reason:'Voluntary shutdown; no fall check.'};
 if(u.voluntaryShutdownRound==null)return null;
 if(u.voluntaryShutdownRound>=round)return {action:'restart',enabled:false,reason:'Must remain offline until a subsequent End Phase.'};
 if(u.restartAttemptRound===round)return {action:'restart',enabled:false,reason:'Restart already attempted this round.'};
 let tn=heatEffects(u.heat).shutdown;
 return {action:'restart',enabled:tn<=12,reason:tn>12?'Heat must be below 30.':tn?`Restart requires ${tn}+ on 2D6.`:'Restart without a heat check.',tn};
}
export function changePower(u,round,action,dice={roll,die:d6}){
 let p=powerAction(u,round);if(!p?.enabled||p.action!==action)throw Error('Power action unavailable');
 if(action==='shutdown'){u.shutdown=true;u.voluntaryShutdownRound=round;return 'reactor shutdown (voluntary; no piloting check)';}
 u.restartAttemptRound=round;let r=p.tn?dice.roll():null;
 if(p.tn&&r<p.tn)return `reactor restart failed (${r}/${p.tn})`;
 u.shutdown=false;u.voluntaryShutdownRound=null;return `reactor restarted voluntarily${p.tn?` (${r}/${p.tn})`:''}`;
}

// AGoAC pp. 12, 32–34, 38, 40–45. Fixed piloting skill 5.
export const pilotTN=pilotTargetNumber;
// AGoAC p. 43, p. 12 (jump into water): keep fall damage and seat-belt
// checks identical in the movement forecast and actual resolution.
export function fallDamage(u,tile,levels=0){let base=Math.ceil(u.tons/10)*(levels+1),water=waterDepth(tile)>=1;return {base,water,amount:water?Math.floor(base/2):base};}
export function seatBeltTN(tn,levels=0){return tn+Math.max(0,levels-1);}
export function fall(u,tiles,tn,dice={roll,die:d6},levels=0){if(u.dead)return;u.prone=true;let facing=dice.die(),arc=['front','right','right','rear','left','left'][facing-1];u.face=(u.face+facing-1)%6;let seat=seatBeltTN(tn,levels),automatic=immobile(u)||seat>12,r=automatic?null:dice.roll(),failed=automatic||r<seat;note(u,`Fall seat-belt check: ${automatic?'automatic wound ('+(immobile(u)?'immobile':seat+'+ impossible')+')':r+'/'+seat+(failed?' failed':' passed')}`);if(failed)wound(u,1,dice);let {base,water,amount}=fallDamage(u,tiles?.get(key(u.q,u.r)),levels);note(u,`falls prone, ${amount} damage (${arc}; facing d6 ${facing}; ${levels} level${levels===1?'':'s'}${water?', '+base+' halved in water':''})`);for(let d=amount;d>0&&!u.dead;d-=5){let r=dice.roll(),i=table[arc==='rear'?'front':arc][r-2],group=Math.min(5,d);note(u,`Fall damage ${group}: location ${r} → ${loc[i]}`);damageAt(u,i,group,arc==='rear',dice,false,r===2);}}
export function checkPSR(u,tiles,extra=0,dice={roll,die:d6},reason='piloting',attempt=false,levels=0){if(u.dead||u.prone&&!attempt)return true;let tn=pilotTN(u,extra),automatic=immobile(u),r=automatic?null:dice.roll();note(u,`${reason}: PSR ${automatic?`automatic failure (immobile; TN ${tn})`:`${r}/${tn}: ${r>=tn?'passed':'failed'}`}`);if(!automatic&&r>=tn)return true;fall(u,tiles,tn,dice,levels);return false;}
export function finishDamagePSR(u,tiles,dice={roll,die:d6}){if(u.dead||u.prone)return;let extra=u.phaseDamage>=20?1:0;if(u.phaseAutoFall){note(u,`damage: PSR automatic fall (destroyed gyro or leg; no avoidance roll)`);fall(u,tiles,pilotTN(u,extra),dice);return;}let n=(u.phasePSR||0)+extra;for(let j=0;j<n&&!u.prone&&!u.dead;j++)checkPSR(u,tiles,extra,dice,'damage');}
export function standCost(u,mode){if(!['walk','run'].includes(mode)||!u.prone||immobile(u)||u.gyroHits>=2||!u.st[6]&&!u.st[7]||(!u.st[6]||!u.st[7])&&!u.st[4]&&!u.st[5]||u.standMode&&u.standMode!==mode)return 0;let m=movement(u),oneLeg=!u.st[6]||!u.st[7];if(oneLeg)return mode==='run'&&!u.standSpent&&m.walk===1?1:0;if(m[mode]>=2)return 2;if(mode==='run'&&m[mode]===1&&!u.standSpent)return 1;return 0;}
// AGoAC pp. 11–12, 43: forecast a single stand, using actual cost and PSR.
export function standForecast(u,tiles,mode){const cost=standCost(u,mode);if(!cost)return null;const tn=pilotTN(u),success=odds(tn),tile=tiles.get(key(u.q,u.r)),seat=seatBeltTN(tn);return {cost,tn,success,heat:1,fallDamage:fallDamage(u,tile).amount,seat,woundIfFall:1-odds(seat)};}
export function attemptStand(u,tiles,mode,dice={roll,die:d6}){let cost=standCost(u,mode);if(!cost)return false;u.standSpent=(u.standSpent||0)+cost;u.standHeat=(u.standHeat||0)+1;u.standMode=mode;u.mode=mode;beginDamagePhase(u);if(checkPSR(u,tiles,0,dice,'stand',true)){u.prone=false;u.freeFacing=true;note(u,'stands successfully');return true;}return false;}

// AGoAC pp. 8, 32–34, 40: separate pre-existing damage triggers; all checks share cumulative pilotTN.
export function damagedMovementChecks(u,mode){
 if(!['run','jump'].includes(mode))return [];
 let out=[];if(u.gyroHits)out.push('damaged gyro '+mode);
 for(let i=0;i<2;i++){if(!u.st[i+6]){if(mode==='jump')out.push('destroyed leg jump');continue;}for(let label of u.legHits[i])if(mode==='jump'||label==='Hip')out.push(label+' '+mode);}
 return out;
}

// Running MP used by standing counts even if no further movement is selected.
// The one-legged standing exception has exactly one check (AGoAC pp. 8, 12).
export function movementEndChecks(u,mode,mp=0){if(u.dead||u.prone||(!mp&&!u.standSpent))return [];if(u.standSpent&&(!u.st[6]||!u.st[7]))return [];return damagedMovementChecks(u,mode);}

// Conditional on the currently previewed route, before any dice are rolled.
// A failed check ends the sequence; the probability is exact for these checks
// only (not damage, later standing attempts, or tactical consequences).
export function movementRisk(u,p,tiles){let mode=p?.mode||u.standMode||'hold',end=tiles.get(key(p?.q??u.q,p?.r??u.r)),checks=[];
 const add=(reason,mod,tile,levels=0)=>{let tn=pilotTN(u,mod);checks.push({reason,tn,levels,damage:fallDamage(u,tile,levels).amount,seat:seatBeltTN(tn,levels),q:tile?.q,r:tile?.r});};
 if(!u.prone&&!u.dead&&p?.cost){let cells=mode==='jump'?[end]:p.path.map(h=>tiles.get(key(h.q,h.r)));for(let tile of cells){let hazard=terrainPSR(tile);if(hazard)add(mode==='jump'?(terrainDepth(tile)?'jump into water':'jump into rubble'):hazard.reason,mode==='jump'?0:hazard.mod,tile,mode==='jump'?terrainDepth(tile):0);}}
 // The planned drop is performed after route hazards, before end-of-movement checks.
 for(let reason of movementEndChecks(p?.drop?{...u,prone:true}:u,mode,p?.cost||0))add(reason,0,end);
 let success=checks.reduce((v,c)=>v*odds(c.tn),1);return {checks,success,risk:1-success};}
