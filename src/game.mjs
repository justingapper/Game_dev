import {planSplitSalvo,splitFireModifier,splitFireForward,shotDetails} from './combat.mjs';
import {physicalOptions,resolvePhysicalSelection,choosePhysical,physicalForecast,resolvePhysical} from './physical.mjs';
import {distance,dirs,heatEffects,targetModifier,odds,moveHeat,projectedHeat,paths,MoveOrder,movementActivation,key,movement,terrainDepth,terrainPSR,immobile} from './engine.mjs';
import {catalog,structure,weapons} from './catalog.mjs';
import {weaponDiceTape,validWeaponRollOrder,loc,roll,makeUnit,heading,line,cover,shotNumber,bestTwist,applyDamage,fireOrders,resolveAttack,endHeat,cluster,beginDamagePhase,finishDamagePSR,checkPSR,attemptStand,standCost,standForecast,recoverPilot,wound,clearLOSLocks,lockLOS,losDetails,legHitProbability,unitLabel,visualState,orientations,validOrientation,validateSalvo,submerged,damagedMovementChecks,changePower,aimLocations,attackZone,table,planAmmo,needsAmmo,heatAmmoTypes,finishHeatAmmo,losCandidates,withLOSPath,pilotTN,prepareFireGeometry,currentFireGeometry,movementEndChecks,movementRisk,movementShotForecast,movementSupportOptions,movementLOSPreview,movementThreatPreview,refreshMovementGeometry} from './combat.mjs';
// 180-degree rotational symmetry in this offset grid: (q,r) -> (26-q,15-r).
// Terrain layout is a scenario-design choice, not a new tabletop rule.
function legacyValleyBoard(){let m=new Map();for(let r=0;r<16;r++)for(let c=0;c<34;c++){let q=c-Math.floor(r/2),h=(x,y,s)=>Math.exp(-((c-x)**2+(r-y)**2)/s),pair=(x,y,s)=>h(x,y,s)+h(33-x,15-y,s),e=pair(12,3,23),w=pair(8,5,13)+pair(13,11,10),river=Math.abs(c-(16.5+3*Math.sin((r-7.5)*.45)))<.85,bridge=river&&(r===4||r===11);let terrain=c<4||c>29?'clear':river&&!bridge?'water':w>.67?'heavy':w>.28?'woods':pair(14,6,2.5)>.42?'rubble':pair(6,10,4)>.4?'rough':'clear';m.set(key(q,r),{q,r,c,terrain,elevation:terrain==='water'?-1:bridge?0:e>.67?2:e>.34?1:0,bridge});}return m;}
// Scenario layouts use only existing standard terrain categories; no new movement,
// LOS, hazard or bridge rules. Each non-default layout is a hand-authored symmetric
// geographic profile. Valley is retained byte-for-byte for old seeded fixtures.
export const boardLayouts=Object.freeze({
 valley:'Winding river, wooded hills and two crossings.',
 woodland:'Broad forest belts, glades and small woodland ponds.',
 alpine:'High rocky ridges, sparse conifers and a low central saddle.',
 badlands:'Dry sandstone mesas, gullies and open maneuvering ground.',
 snow:'Frozen-looking open plains, cold lakes and sheltered woods.',
 ash:'Broken volcanic ridges, rubble fields and sparse scrub; no lava hazards.',
 scenic:'Rolling hills, woodland pockets and a pair of scenic lakes.'
});
// Three curated, deterministic scenario variants per biome. The default is
// deliberately unchanged for saved games and established regression fixtures.
export const boardVariants=Object.freeze({classic:'Original battlefield',ridge:'Offset ridges',basin:'Broad basin'});
export function makeBoard(layout='valley',variant='classic'){
 if(!Object.hasOwn(boardLayouts,layout))throw Error('Unknown battlefield layout');
 if(!Object.hasOwn(boardVariants,variant))throw Error('Unknown battlefield variant');
 if(layout==='valley'&&variant==='classic')return legacyValleyBoard();
 const m=new Map();
 for(let r=0;r<16;r++)for(let c=0;c<34;c++){
  const q=c-Math.floor(r/2);
  // Odd-symmetric coordinate warps shift whole landforms, not individual hexes.
  // Both fields are smooth; rotation still maps one deployment to the other.
  const u=c-16.5,v=r-7.5,xx=variant==='ridge'?c+2.7*Math.sin(v*.31)+.11*u:variant==='basin'?16.5+u*.83-1.9*Math.sin(v*.28):c,
   yy=variant==='ridge'?r+1.25*Math.sin(u*.19):variant==='basin'?7.5+v*1.15-1.15*Math.sin(u*.21):r;
  const h=(x,y,sx,sy=sx)=>Math.exp(-((xx-x)**2/sx+(yy-y)**2/sy)),pair=(x,y,sx,sy=sx)=>h(x,y,sx,sy)+h(33-x,15-y,sx,sy);
  let relief=0,woods=0,rock=0,rubble=0,wet=false,bridge=false;
  switch(layout){
   case 'valley':
    relief=pair(12,3,23,12)*2.1;woods=pair(8,5,13)+pair(13,11,10);rock=pair(6,10,4);rubble=pair(14,6,2.5);
    // River and crossing positions are scenario geometry, not extra rules.
    wet=Math.abs(c-(16.5+(variant==='ridge'?4.2:2.2)*Math.sin(v*(variant==='ridge'?.39:.57))))<1.1;
    bridge=wet&&(r===4||r===11);if(bridge)wet=false;break;
   case 'woodland':
    woods=pair(9,3,32,11)+pair(13,10,22,12)+pair(17,2,10,6);relief=pair(11,4,19,10)*1.6;wet=pair(18,4,5,2.8)>.53;rock=pair(6,10,4,4);break;
   case 'alpine':
    relief=pair(14,2,40,8)*3.4+pair(20,5,10,4)*1.5;woods=pair(8,10,16,7)*.73;rock=pair(14,2,42,13)+pair(20,5,12,6);rubble=pair(11,5,5,3);wet=pair(22,2,5,2)>.70;break;
   case 'badlands':
    relief=pair(11,3,27,5)*2.8+pair(20,4,8,8)*1.8;rock=pair(11,3,32,9)+pair(20,4,10,10);rubble=pair(15,5,12,2);woods=pair(8,11,8,4)*.42;break;
   case 'snow':
    relief=pair(11,2,23,7)*1.8;wet=pair(13,10,18,5)>.54;woods=pair(8,5,14,5)*.9+pair(19,2,7,4)*.7;rock=pair(10,2,5,4);break;
   case 'ash':
    relief=pair(13,3,15,10)*2.8+pair(21,4,14,4)*1.9;rock=pair(13,3,22,13);rubble=pair(8,9,13,5)+pair(19,3,10,5);woods=pair(10,13,8,3)*.38;break;
   case 'scenic':
    relief=pair(10,4,24,13)*2.0+pair(20,2,10,5)*1.3;woods=pair(10,6,15,8)+pair(21,3,12,6)*.8;wet=pair(15,3,10,4)>.56;rock=pair(20,2,6,4);rubble=pair(7,11,3,3);break;
  }
  let elevation=Math.min(3,Math.floor(relief+.4)),terrain=wet?'water':rubble>.54?'rubble':rock>.51?'rough':woods>.78?'heavy':woods>.32?'woods':'clear';
  // Clear deployment areas and preserve a dry central saddle. The saddle follows
  // the low ground and is only a scenario feature, not a special movement rule.
  if(c<4||c>29){terrain='clear';elevation=0;}
  else if(layout!=='valley'&&(r===7||r===8)&&terrain==='water'){terrain='clear';elevation=0;}
  if(terrain==='water')elevation=-1;
  if(bridge){terrain='clear';elevation=0;}
  m.set(key(q,r),{q,r,c,terrain,elevation,bridge});
 }
 return m;
}
export const roster=[1,4,9,13]; // 220 tons each side, mirrored variants
export function makeTeams(ids=roster){return ['P','E'].flatMap(side=>ids.map((n,i)=>{let r=side==='P'?2+i*3:13-i*3,c=side==='P'?2:31;return makeUnit(n,side,i,c-Math.floor(r/2),r)}));}
export function expected(w,tn,a,b,tiles,geometry){if(tn>12)return 0;let info;if(a&&b&&tiles){geometry=currentFireGeometry(a,b,tiles,geometry);info=geometry?.info??losDetails(a,b,tiles);if(info.blocked)return 0;}let v=weapons[w.w],h=v[7]?cluster[v[7]].reduce((s,n,i)=>s+n*(6-Math.abs(7-(i+2)))/36,0):1;return odds(tn)*v[1]*h*(info?.partial?1-(geometry?.legProbability??legHitProbability(a,b,tiles)):1);}
// AI heuristic only: reward exposing internals and disabling valuable components.
// Combat resolution, legal aims and dice probabilities are unchanged.
function aimUtility(b,i,damage,zone){let armor=zone==='rear'&&i>=1&&i<=3?b.rear[i]:b.armor[i],internal=b.st[i];if(!internal)return damage;let importance=i<=1?1.6:i<=3?1:.5;return damage+importance*(Math.min(internal,Math.max(0,damage-armor))*.5+(damage>=armor+internal?damage*.65:0));}
export function fireChoice(a,b,w,tiles,tw,geometry){geometry=currentFireGeometry(a,b,tiles,geometry);let tn=shotNumber(a,b,w,tiles,tw,null,geometry),score=expected(w,tn,a,b,tiles,geometry),best={x:w,tn,aim:null,score};if(!immobile(b)||weapons[w.w][7]||tn===99&& !aimLocations(a,b,w,tiles,geometry).length)return best;
 let options=aimLocations(a,b,w,tiles,geometry);if(!options.length)return best;let info=geometry?.info??losDetails(a,b,tiles),zone=geometry?.zone??attackZone(a,b,info.path),row=table[zone==='rear'?'front':zone],d=weapons[w.w][1],weights=row.map((i,j)=>6-Math.abs(5-j)),sum=0,mass=0;
 for(let j=0;j<row.length;j++){if(info.partial&&row[j]>=6)continue;sum+=weights[j]*aimUtility(b,row[j],d,zone);mass+=weights[j];}
 best.score=odds(tn)*sum/36;let fallback=sum/mass;
 for(let aim of options){let i=loc.indexOf(aim);if(!b.st[i])continue;let atn=shotNumber(a,b,w,tiles,tw,aim,geometry);if(atn>12)continue;let value=odds(atn)*(16*aimUtility(b,i,d,zone)+20*fallback)/36;if(value>best.score+1e-9||Math.abs(value-best.score)<1e-9&&best.aim===null&&aim==='CT')best={x:w,tn:atn,aim,score:value};}
 return best;}
// Exact single-target salvo optimization for the AI and player recommendations.
// Group identical weapon types (same heat cost), then solve a small heat-budget
// dynamic program. This is a controller preference, not a new combat rule.
export function optimizeSalvo(a,choices,tile){
 let groups=new Map(),ammo={};for(let bin of a.ammo)ammo[bin.w]=(ammo[bin.w]||0)+bin.n;
 for(let c of choices){if(c.tn>12)continue;let type=c.x.w;if(!groups.has(type))groups.set(type,[]);groups.get(type).push(c);}
 const limit=Math.max(8,a.heat),project=h=>projectedHeat(a,a.mode,a.steps,h,tile);
 let states=new Map([[0,{score:0,items:[]}]]),singles=[];
 for(let [type,group] of groups){group.sort((x,y)=>y.score-x.score||x.x.j-y.x.j);let v=weapons[type],max=Math.min(group.length,needsAmmo(group[0].x)?(ammo[type]||0):group.length),next=new Map(states);
  if(max)singles.push(group[0]);let sum=0;
  for(let n=1;n<=max;n++){sum+=group[n-1].score;for(let [h,state] of states){let heat=h+n*v[2];if(project(heat)>limit)continue;let score=state.score+sum,old=next.get(heat);if(!old||score>old.score+1e-9)next.set(heat,{score,items:[...state.items,...group.slice(0,n)]});}}
  states=next;
 }
 let best={score:-Infinity,items:[],heat:Infinity};
 const consider=(h,score,items)=>{let net=score-project(h)*.2;if(net>best.score+1e-9||Math.abs(net-best.score)<=1e-9&&(h<best.heat||h===best.heat&&items.length<best.items.length))best={score:net,items,heat:h};};
 for(let [h,s] of states)consider(h,s.score,s.items);
 // A single valuable shot may justify exceeding the normal heat budget.
 for(let c of singles)consider(weapons[c.x.w][2],c.score,[c]);
 return best;
}
// Path-conditional, single-orientation normal-shot planning. Reuses the existing
// heat/ammo-aware controller heuristic; no dice, locks or declarations.
// Legacy third argument is presentation-only: never trust cached weapon TNs.
export function movementSalvoForecast(info,tiles,_forecasts,physicalTargets=[]){
 info=refreshMovementGeometry(info,tiles);if(!info)return [];
 const {from,to,paths}=info,tile=tiles.get(key(from.q,from.r));
 const joint=!from.prone&&!immobile(from)&&physicalTargets.some(b=>!b.dead&&b.side!==from.side&&distance(from,b)===1);
 return paths.map(path=>{
  const geometry=prepareFireGeometry(from,to,tiles,path.id);
  let best=null;
  for(let tw of orientations(from)){
   const choices=from.weap.map(x=>{let tn=shotNumber(from,to,x,tiles,tw,null,geometry);return {x,tn,score:expected(x,tn,from,to,tiles,geometry)};});
   for(let mask=0;mask<(joint?4:1);mask++){
    const eligible=choices.filter(c=>!(mask&1&&c.x.l==='LA')&&!(mask&2&&c.x.l==='RA'));
    const plan=optimizeSalvo(from,eligible,tile),ws=plan.items.map(c=>c.x.j),end=projectedHeat(from,from.mode,from.steps,plan.heat,tile);
    const candidate={tw,ws,weaponHeat:plan.heat,end,score:plan.score,damage:plan.items.reduce((s,c)=>s+c.score,0),ammoBins:planAmmo(from,ws)};
    const consider=c=>{if(joint){c.melee=movementMeleeValue(from,physicalTargets,tiles,c);c.combinedScore=1.7*c.score+c.melee;}if(!best||(c.combinedScore??c.score)>(best.combinedScore??best.score)+1e-9)best=c;};
    consider(candidate);
    // Passing is legal even if all useful weapon mounts would prevent a punch.
    if(joint&&mask===0){const empty=optimizeSalvo(from,[],tile);consider({tw,ws:[],weaponHeat:0,end:projectedHeat(from,from.mode,from.steps,0,tile),score:empty.score,damage:0,ammoBins:planAmmo(from,[])});}
   }
  }
  return best;
 });
}
// Rank complete mutually exclusive supporting-arm plans, not individual shots.
// A separate candidate per path preserves defender-selectable geometry.
export function movementSupportForecast(info,tiles,physicalTargets=[]){
 info=refreshMovementGeometry(info,tiles);if(!info)return [];
 const candidates=movementSupportOptions(info).map(supportArm=>{
  const view={...info,from:{...info.from,supportArm}},forecasts=movementShotForecast(view,tiles),plans=movementSalvoForecast(view,tiles,undefined,physicalTargets);
  return {supportArm,forecasts,plans};
 });
 return info.paths.map((_,i)=>{
  const options=candidates.map(c=>({supportArm:c.supportArm,rows:c.forecasts[i],plan:c.plans[i]}));
  const best=options.reduce((a,b)=>(b.plan.combinedScore??b.plan.score)>(a.plan.combinedScore??a.plan.score)+1e-9?b:a);
  return {best,options};
 });
}
// A single mounted weapon, not a hypothetical full salvo. Evaluate every legal
// orientation and supporting arm using current geometry, then report the
// defender's least favorable path. No ammunition, heat or dice are consumed.
export function movementMountForecast(info,tiles,j){
 info=refreshMovementGeometry(info,tiles);if(!info||!Number.isInteger(j)||!info.from.weap.some(w=>w.j===j))return null;
 const {from,to,paths}=info,weapon=from.weap.find(w=>w.j===j),supports=movementSupportOptions(info);
 const results=paths.map(path=>{
  const geometry=prepareFireGeometry(from,to,tiles,path.id);let best={tn:99,probability:0,damage:0};
  for(const supportArm of supports){const view={...from,supportArm};for(const tw of orientations(view)){
   const tn=shotNumber(view,to,weapon,tiles,tw,null,geometry),probability=odds(tn),damage=expected(weapon,tn,view,to,tiles,geometry);
   if(tn<best.tn)best={tn,probability,damage,tw,supportArm};
  }}return {id:path.id,...best};
 });
 return {paths:results,probability:Math.min(...results.map(x=>x.probability)),damage:Math.min(...results.map(x=>x.damage))};
}
// Exposure is a scenario-planning estimate, not a damage resolution rule.
// Each enemy has its own defender-selectable path and independent ammo/heat.
export function movementLanceThreat(a,units,tiles,preview=null){
 const enemies=[];
 for(const b of units){
  const outgoing=movementLOSPreview(a,b,tiles,preview);
  if(!outgoing)continue;
  const info=movementThreatPreview(outgoing,tiles),plans=movementSupportForecast(info,tiles);
  const paths=info.paths.map((path,i)=>({id:path.id,blocked:path.blocked,damage:plans[i].best.plan.damage}));
  const damage=paths.map(p=>p.damage);
  enemies.push({id:b.id,name:b.name,moved:!!b.moved,distance:info.distance,paths,min:Math.min(...damage),max:Math.max(...damage)});
 }
 return {enemies,min:enemies.reduce((n,e)=>n+e.min,0),max:enemies.reduce((n,e)=>n+e.max,0)};
}
export function chooseFire(a,targets,tiles,geometryCache=new Map()){let best={score:-Infinity,a,b:null,ws:[],tw:0,aims:{}};for(let b of targets){let k=`${a.q},${a.r},${+a.prone}|${b.q},${b.r},${+b.prone},${b.face}`,geometry=currentFireGeometry(a,b,tiles,geometryCache.get(k));if(!geometry){geometry=prepareFireGeometry(a,b,tiles);geometryCache.set(k,geometry);}for(let tw of orientations(a)){let s=optimizeSalvo(a,a.weap.map(x=>fireChoice(a,b,x,tiles,tw,geometry)),tiles.get(key(a.q,a.r))),ws=s.items.map(c=>c.x.j),aims={};for(let c of s.items)if(c.aim!==null)aims[c.x.j]=c.aim;if(s.score>best.score)best={score:s.score,a,b,ws,tw,aims};}}return best;}
// Evaluate both legal supporting arms without changing the live unit or consuming dice.
// Keep the existing arm on ties; the human can still override the recommendation.
export function chooseSupportFire(a,targets,tiles,geometryCache=new Map()){let best={...chooseFire(a,targets,tiles,geometryCache),supportArm:a.supportArm};if(a.prone&&a.st[4]&&a.st[5]){let other=a.supportArm==='LA'?'RA':'LA',candidate=chooseFire({...a,supportArm:other},targets,tiles,geometryCache);if(candidate.score>best.score+1e-9)best={...candidate,a,supportArm:other};}// A no-fire declaration can still legally twist the torso for punches.
 // Keep neutral on ties, and do not change a selected weapon salvo.
 if(!best.ws.length&&!a.prone&&!immobile(a)&&targets.some(b=>distance(a,b)===1)){
  let value=movementMeleeValue(a,targets,tiles,best);
  for(let tw of orientations(a)){let candidate={...best,tw},v=movementMeleeValue(a,targets,tiles,candidate);if(v>value+1e-9){best=candidate;value=v;}}
 }
 return best;}
// Controller heuristic: value physical attacks that remain legal AFTER the
// planned weapon salvo, using its exact firing mounts and orientation.
// No hypothetical attacks are declared.
export function movementMeleeValue(a,targets,tiles,fire){
 if(a.prone||immobile(a))return 0;
 let adjacent=targets.filter(b=>distance(a,b)===1);if(!adjacent.length)return 0;
 let view={...a,torsoTwist:fire.tw===2?0:fire.tw,armsReversed:fire.tw===2,firedLocations:[...new Set(fire.ws.map(j=>a.weap[j].l))]};
 return choosePhysical(view,adjacent,tiles).reduce((n,o)=>n+odds(o.tn)*physicalForecast(o,tiles).mean,0);
}
// Weapon-declaration AI: compare the ordinary salvo with alternatives that
// reserve either or both arms for physical attacks. Keep the normal planner
// for nonadjacent, prone and immobile units. score remains weapon utility;
// combinedScore is controller utility, never a combat modifier.
export function chooseJointFire(a,targets,tiles,{physicalTargets=targets,fixedSupport=false,geometryCache=new Map()}={}){
 const cache=geometryCache,baseline=fixedSupport?{...chooseFire(a,targets,tiles,cache),supportArm:a.supportArm}:chooseSupportFire(a,targets,tiles,cache);
 // For a fixed hypothetical position, physical legality and expected damage
 // depend on torso orientation and which limbs fired, not the ranged target,
 // aim, or individual weapons. The cache is local to this planning call.
 const meleeCache=new Map();
 const value=f=>{
  const limbs=f.ws.reduce((mask,j)=>mask|({LA:1,RA:2,LL:4,RL:8}[a.weap[j].l]||0),0),k=f.tw*16+limbs;
  if(!meleeCache.has(k))meleeCache.set(k,movementMeleeValue(a,physicalTargets,tiles,f));
  return 1.7*f.score+meleeCache.get(k);
 };
 let best={...baseline,combinedScore:value(baseline)};
 if(a.prone||immobile(a)||!physicalTargets.some(b=>distance(a,b)===1))return best;
 const consider=f=>{let combinedScore=value(f);if(combinedScore>best.combinedScore+1e-9)best={...f,combinedScore};};
 const tile=tiles.get(key(a.q,a.r));
 for(let tw of orientations(a)){
  const empty=optimizeSalvo(a,[],tile);
  consider({a,b:null,ws:[],tw,aims:{},score:empty.score,supportArm:a.supportArm});
  for(let b of targets){
   let k=`${a.q},${a.r},${+a.prone}|${b.q},${b.r},${+b.prone},${b.face}`,geometry=currentFireGeometry(a,b,tiles,cache.get(k));
   if(!geometry){geometry=prepareFireGeometry(a,b,tiles);cache.set(k,geometry);}
   const choices=a.weap.map(x=>fireChoice(a,b,x,tiles,tw,geometry));
   // Masks that exclude no additional usable weapons yield exactly the
   // same optimizer inputs. Keep the first occurrence to preserve ties.
   const seen=new Set();
   for(let mask=0;mask<4;mask++){
    const eligible=choices.filter(c=>c.tn<=12&&!(mask&1&&c.x.l==='LA')&&!(mask&2&&c.x.l==='RA'));
    const signature=eligible.map(c=>c.x.j).join(',');
    if(seen.has(signature))continue;seen.add(signature);
    const plan=optimizeSalvo(a,eligible,tile),ws=plan.items.map(c=>c.x.j),aims={};
    for(let c of plan.items)if(c.aim!==null)aims[c.x.j]=c.aim;
    consider({a,b,ws,tw,aims,score:plan.score,supportArm:a.supportArm});
   }
  }
 }
 return best;
}
// Declaration-only AI heuristic; movement previews remain unchanged.
// Pick the best recipient per mount for each primary/orientation/support arm,
// then reuse the shared heat/ammunition optimizer and actual split validator.
export function chooseTacticalFire(a,targets,tiles){
 let best=chooseJointFire(a,targets,tiles);const tile=tiles.get(key(a.q,a.r));
 if(targets.length<2||immobile(a))return best;
 const geometries=new Map(targets.map(b=>[b,prepareFireGeometry(a,b,tiles)]));
 const arms=a.prone&&a.st[4]&&a.st[5]?[a.supportArm,a.supportArm==='LA'?'RA':'LA']:[a.supportArm];
 for(const supportArm of arms){const view={...a,supportArm};
  for(const tw of orientations(view)){
   const forward=targets.filter(b=>splitFireForward(view,b,tw)),options=new Map();
   for(const b of targets){const geometry=geometries.get(b);for(const w of view.weap){const c=fireChoice(view,b,w,tiles,tw,geometry);if(c.tn>12)continue;const d=shotDetails(view,b,w,tiles,tw,c.aim,false,geometry);if(d.raw===null)continue;options.set(`${b.id}:${w.j}`,{...c,b,raw:d.raw});}}
   for(const primary of targets){
    const choices=[];
    for(const w of view.weap){let choice=null;for(const b of targets){
     if(!forward.includes(primary)&&forward.includes(b))continue;
     const c=options.get(`${b.id}:${w.j}`);if(!c)continue;
     const tn=Math.max(2,c.raw+splitFireModifier(view,b,primary.id,tw));if(tn>12)continue;
     const candidate={...c,tn,score:c.score*odds(tn)/odds(c.tn)};
     if(!choice||candidate.score>choice.score+1e-9||Math.abs(candidate.score-choice.score)<=1e-9&&b===primary)choice=candidate;
    }if(choice)choices.push(choice);}
    const masks=targets.some(b=>distance(a,b)===1)&&!a.prone?[0,1,2,3]:[0];
    for(const mask of masks){const plan=optimizeSalvo(view,choices.filter(c=>!(mask&1&&c.x.l==='LA')&&!(mask&2&&c.x.l==='RA')),tile),byTarget=new Map();
     for(const c of plan.items){if(!byTarget.has(c.b))byTarget.set(c.b,{b:c.b,ws:[],aims:{}});const group=byTarget.get(c.b);group.ws.push(c.x.j);if(c.aim!==null)group.aims[c.x.j]=c.aim;}
     if(byTarget.size<2||!byTarget.has(primary))continue;
     const groups=[...byTarget.values()],ws=plan.items.map(c=>c.x.j),candidate={a,b:primary,ws,tw,groups,supportArm,score:plan.score,aims:Object.assign({},...groups.map(g=>g.aims))};
     candidate.combinedScore=1.7*candidate.score+movementMeleeValue(view,targets,tiles,candidate);
     if(candidate.combinedScore<=best.combinedScore+1e-9)continue;
     try{planSplitSalvo(view,groups,primary.id,tiles,tw);}catch{continue;}
     best=candidate;
    }
   }
  }
 }
 return best;
}
function firePlanTargets(o){return o.groups?o.groups.map(g=>g.b):o.b&&o.ws.length?[o.b]:[];}
// Controller heuristic: evaluate legal alternate routes as distinct candidates.
// Their different final movement segments can change TMM, even at the same hex/facing.
export function chooseMove(a,units,tiles,{defensive=true,combinedMelee=true,jointFire=combinedMelee}={}){
 let occupied=new Set(units.filter(u=>u!==a&&!u.dead).map(u=>key(u.q,u.r))),targets=units.filter(u=>u.side!==a.side&&!u.dead),o=new MoveOrder(a,tiles,occupied,new Set(units.filter(u=>u!==a&&!u.dead&&u.side===a.side).map(u=>key(u.q,u.r)))),best={score:-Infinity,p:null};if(!targets.length)return o;
 let geometryCache=new Map(),shortlist=new Map();
 const melee=(u,fire)=>combinedMelee||!fire.ws.length?movementMeleeValue(u,targets,tiles,fire):0;
 // Reuse the declaration planner only at adjacent positions; preserve shared LOS geometry.
 const planFire=u=>jointFire&&combinedMelee&&!u.prone&&!immobile(u)&&targets.some(b=>distance(u,b)===1)?chooseJointFire(u,targets,tiles,{geometryCache}):chooseSupportFire(u,targets,tiles,geometryCache);
 const evaluate=p=>{let temp={...a,...p},d=Math.min(...targets.map(b=>distance(temp,b))),h=tiles.get(key(p.q,p.r)),fire=planFire(temp),shoot=fire.score,risk=movementRisk(a,p,tiles).risk;
  let score=(fire.combinedScore??(shoot*1.7+melee(temp,fire)))-d*.75+targetModifier(p.steps,p.mode==='jump')*.5+(h.terrain==='woods'?1:h.terrain==='heavy'?1.5:0)+h.elevation*.4-moveHeat(p.mode,p.steps)*.15-risk*4;
  if(score>best.score+1e-9)best={score,p};
  if(defensive){const k=`${p.q},${p.r},${p.face},${p.mode},${p.steps}`;let old=shortlist.get(k);if(!old||score>old.score+1e-9)shortlist.set(k,{score,p});}};
 for(let mode of ['walk','run','jump'])for(let arr of o.ranges[mode].values())for(let p of arr){if(p.cost===0&&!a.freeFacing)continue;evaluate(p);
  if(mode!=='jump'&&!p.minimum&&p.path.some(h=>terrainPSR(tiles.get(key(h.q,h.r))))){
   // Do not mutate the live unit or the eventual selected order while scoring.
   let alt=o.alternateRange(mode).get(key(p.q,p.r))?.find(x=>x.face===p.face);
   if(alt&&!alt.minimum&&movementRisk(a,alt,tiles).risk<movementRisk(a,p,tiles).risk-1e-12)evaluate({...alt,route:'avoid'});
  }}
 let h=tiles.get(key(a.q,a.r)),held={...a,mode:a.standMode||'hold',steps:0},heldFire=planFire(held),hold=(heldFire.combinedScore??(heldFire.score*1.7+melee(held,heldFire)))-Math.min(...targets.map(b=>distance(a,b)))*.75+(h.terrain==='woods'?1:h.terrain==='heavy'?1.5:0)+h.elevation*.4-moveHeat(a.standMode||'hold',0)*.15-movementRisk(a,null,tiles).risk*4;
 // Bounded second pass: compare incoming normal-shot exposure at the most
 // promising legal positions, plus holding. This is a controller heuristic,
 // not a combat modifier. Use conservative maximum across alternate LOS paths.
 if(defensive){let ranked=[...shortlist.values()].sort((x,y)=>y.score-x.score).slice(0,8);let choice={p:null,score:hold-.35*movementLanceThreat(a,targets,tiles).max};for(let c of ranked){let score=c.score-.35*movementLanceThreat(a,targets,tiles,c.p).max;if(score>choice.score+1e-9)choice={p:c.p,score};}best=choice;}else if(best.score<=hold)best.p=null;
 if(best.p)o.select(best.p.q,best.p.r,best.p.mode,best.p.face,best.p.route);o.tacticalScore=best.p||defensive?best.score:hold;return o;
}
// Controller policy, not a tabletop rule: compare the legal post-stand plans
// conditional on success. Both modes use the same actual stand PSR. Preserve
// remaining MP, committed mode, heat and free facing in the hypothetical state.
export function chooseStandMode(a,units,tiles){
 const options=['walk','run'].map(mode=>({mode,forecast:standForecast(a,tiles,mode)})).filter(x=>x.forecast?.success>0);
 if(options.length<2)return options[0]?.mode??null;
 let best=null;
 for(let {mode,forecast} of options){
  let hypothetical={...a,prone:false,standMode:mode,mode,standSpent:(a.standSpent||0)+forecast.cost,standHeat:(a.standHeat||0)+forecast.heat,freeFacing:true};
  let plan=chooseMove(hypothetical,units.map(u=>u===a?hypothetical:u),tiles);
  let score=plan.tacticalScore??0;
  if(!best||score>best.score+1e-9)best={mode,score};
 }
 return best.mode;
}
export function phaseQueue(units,first){let n={P:units.filter(u=>u.side==='P'&&!u.dead).length,E:units.filter(u=>u.side==='E'&&!u.dead).length},q=[],other=first==='P'?'E':'P';while(n.P+n.E){let counts={P:n.E?Math.max(1,Math.floor(n.P/n.E)):n.P,E:n.P?Math.max(1,Math.floor(n.E/n.P)):n.E};for(let s of [first,other]){let count=Math.min(n[s],counts[s]);for(let i=0;i<count;i++)q.push(s);n[s]-=count;}}return q;}
// AGoAC printed pp. 7, 34: a draw when neither surviving force can move or damage the other.
// Conservative permanent capability test: no legs means no movement or standing;
// without both arms a prone unit cannot fire. With both arms, preserve any potential
// future shot (even if currently blocked, overheated, shut down or unconscious).
export function permanentlyHelpless(u){return !u.st[6]&&!u.st[7]&&(!u.st[4]||!u.st[5]||u.sensorHits>=2||!u.weap.some(w=>!w.broken&&u.st[loc.indexOf(w.l)]>0&&!['LL','RL'].includes(w.l)&&(!needsAmmo(w)||u.ammo.some(a=>a.w===w.w&&a.n>0))));}
export function battleOutcome(units){let p=units.filter(u=>u.side==='P'&&!u.dead),e=units.filter(u=>u.side==='E'&&!u.dead);if(!p.length&&!e.length)return {label:'DRAW',reason:'Both forces destroyed.'};if(!p.length)return {label:'RED LANCE VICTORY',reason:'No surviving Blue Mechs.'};if(!e.length)return {label:'BLUE LANCE VICTORY',reason:'No surviving Red Mechs.'};if([...p,...e].every(permanentlyHelpless))return {label:'DRAW',reason:'Neither surviving force can move or damage the other.'};return null;}
export class Game{constructor(ids=roster,layout='valley',variant='classic'){this.tiles=makeBoard(layout,variant);this.units=makeTeams(ids);this.round=0;this.log=[];this.highlights=[];this.phaseReplay=[];this.startRound();} alive(side){return this.units.filter(u=>!u.dead&&(!side||u.side===side));} startRound(initiativeRoll=roll){if(this.phase==='over')throw Error('Battle already complete');if(this.phase!==undefined&&this.phase!=='end')throw Error('Next round requires completed End Phase');clearLOSLocks(this.tiles);this.losChoices=[];delete this.losPending;this.round++;this.movementVisuals=[];this.highlights=[];this.phaseReplay=[];delete this.weaponRolls;delete this.weaponRollSequence;for(let u of this.alive()){u.round=this.round;u.standSpent=0;u.standHeat=0;u.standMode=null;u.freeFacing=false;u.steps=0;u.mode='hold';u.moved=false;u.fired=false;u.physicalDone=false;u.firedLocations=[];u.torsoTwist=0;u.armsReversed=false;}let a,b;do{a=initiativeRoll();b=initiativeRoll();if(a===b)this.log.unshift(`Round ${this.round} • Initiative tie (Blue ${a}, Red ${b}); reroll`);}while(a===b);this.first=a>b?'E':'P';this.phase='move';this.queue=phaseQueue(this.units,this.first);this.orders=[];this.physicalOrders=[];this.movementActivations=[];delete this.physicalActivations;this.log.unshift(`Round ${this.round} • ${a>b?'Blue':'Red'} wins initiative (${a}–${b})`);} pending(s){return this.alive(s).filter(u=>!u[this.phase==='move'?'moved':this.phase==='physical'?'physicalDone':'fired']);} movementOrder(a){return new MoveOrder(a,this.tiles,new Set(this.alive().filter(u=>u!==a).map(u=>key(u.q,u.r))),new Set(this.alive(a.side).filter(u=>u!==a).map(u=>key(u.q,u.r))));} commitMove(o,dice){if(this.phase!=='move'||!(o instanceof MoveOrder)||o.committed||!this.alive().includes(o.unit)||o.unit.side!==this.queue[0]||o.unit.moved)throw Error('Invalid movement activation');if(o.activation!==movementActivation(o.unit))throw Error('Movement preview no longer legal: activation or posture changed');let u=o.unit,p=o.preview,wasProne=u.prone,from=visualState(u),traversed=[];
 // Revalidate a confirmed route against the current board and unit state; a
 // stale or edited preview must not teleport a unit or spend its activation.
 if(p){let fresh=this.movementOrder(u);if(!fresh.restorePreview(p))throw Error('Movement preview no longer legal');}
 o.confirm();beginDamagePhase(u);if(p?.cost&&!u.dead){if(p.mode!=='jump'){for(let h of p.path){traversed.push({q:h.q,r:h.r,face:h.face});let hazard=terrainPSR(this.tiles.get(key(h.q,h.r)));if(hazard){Object.assign(u,{q:h.q,r:h.r,face:h.face,steps:h.steps});if(!checkPSR(u,this.tiles,hazard.mod,dice,hazard.reason))break;}}if((!u.prone||wasProne)&&!u.dead)Object.assign(u,{q:p.q,r:p.r,face:p.face,steps:p.steps});}else{traversed=p.path.map(h=>({q:h.q,r:h.r,face:p.face}));let landing=this.tiles.get(key(u.q,u.r)),hazard=terrainPSR(landing);if(hazard)checkPSR(u,this.tiles,0,dice,terrainDepth(landing)?'jump into water':'jump into rubble',false,terrainDepth(landing));}}// Voluntary drop is the last MP expenditure; a prone Mech ignores end-of-movement PSRs.
 if(p?.drop&&!u.prone&&!u.dead){u.prone=true;u.events.push('voluntarily drops prone (1 MP)');this.highlights.unshift(`${unitLabel(u)} voluntarily drops prone`);}for(let reason of movementEndChecks(u,u.mode,p?.cost||0)){if(!checkPSR(u,this.tiles,0,dice,reason))break;}let to=visualState(u);if(traversed.length||from.face!==to.face||from.prone!==to.prone||p?.mode==='jump'){let move={id:u.id,mode:u.mode,from,to,path:traversed};(this.movementVisuals??=[]).push(move);if(!from.prone&&to.prone&&u.events.some(e=>e.includes('falls prone'))){let cause=u.events.filter(e=>e.includes('PSR')||e.includes('falls prone')).join('; ');this.highlights.unshift(`${unitLabel(u)} fell during movement${cause?' — '+cause:''}`);}}
 this.log.unshift(...u.events.splice(0).reverse().map(e=>`${unitLabel(u)}: ${e}`));completeMovementActivation.call(this,u);}
 // Scenario elimination is terminal even if the destroyed unit fell before
 // the remaining force activated. A dead Mech must never submit a new order.
 
 stand(a,mode,dice){if(this.phase!=='move'||!this.alive().includes(a)||a.side!==this.queue[0]||a.moved||!standCost(a,mode))return false;let result=attemptStand(a,this.tiles,mode,dice);this.log.unshift(...a.events.splice(0).reverse().map(e=>`${unitLabel(a)}: ${e}`));if(a.dead)completeMovementActivation.call(this,a);return result;} commitFire(a,b,ws,tw=0,aims={},ammoChoices={},supportArm=a?.supportArm){if(this.phase!=='fire'||this.losPending||!this.alive().includes(a)||a.side!==this.queue[0]||a.fired)throw Error('Invalid fire activation');if(!['LA','RA'].includes(supportArm)||!a.prone&&supportArm!==a.supportArm)throw Error('Invalid supporting arm');if(b!=null&&(!this.alive().includes(b)||b.side===a.side))throw Error('Invalid enemy target: must be a living opposing unit in this battle');validateSalvo({...a,supportArm},b,ws,this.tiles,tw,aims);let ammoBins=planAmmo(a,ws,ammoChoices);if(b&&ws.length)lockLOS(a,b,this.tiles);for(let i of Object.values(ammoBins))a.ammo[i].n--;a.supportArm=supportArm;this.orders.push({a,b,ws:[...ws],tw,ammoBins,...(Object.keys(aims).length?{aims:{...aims}}:{})});a.torsoTwist=tw===2?0:tw;a.armsReversed=tw===2;a.fired=true;this.queue.shift();if(!this.queue.length){this.phase='resolve';}}// Validate every group and reserve ammo atomically before committing any LOS.
 // Red split-fire requires every ambiguous defender path to be resolved first.
 commitSplitFire(a,groups,primary,tw=0,ammoChoices={},supportArm=a?.supportArm,weaponOrder=null){
  if(this.phase!=='fire'||this.losPending||!this.alive().includes(a)||a.side!==this.queue[0]||a.fired)throw Error('Invalid fire activation');
  if(!['LA','RA'].includes(supportArm)||!a.prone&&supportArm!==a.supportArm)throw Error('Invalid supporting arm');
  if(!Array.isArray(groups)||groups.some(x=>!this.alive().includes(x?.b)||x.b.side===a.side))throw Error('Invalid split targets');
  const plan=planSplitSalvo({...a,supportArm},groups,primary,this.tiles,tw,ammoChoices);
  if(a.side==='E'&&groups.some(({b})=>{let l=losDetails(a,b,this.tiles);return l.split&&!l.locked;}))throw Error('Red split fire requires defender LOS selection first');
  const all=groups.flatMap(x=>x.ws),ws=weaponOrder??all;
  if(!Array.isArray(ws)||ws.length!==all.length||new Set(ws).size!==ws.length||ws.some(j=>!all.includes(j)))throw Error('Invalid split weapon order');
  const b=groups.find(x=>x.b.id===primary).b,targets={},aims={};
  for(const group of groups)for(const j of group.ws){targets[j]=group.b;if(group.aims?.[j])aims[j]=group.aims[j];}
  for(const group of groups)lockLOS(a,group.b,this.tiles);
  for(const i of Object.values(plan.ammoBins))a.ammo[i].n--;
  a.supportArm=supportArm;this.orders.push({a,b,ws:[...ws],tw,ammoBins:plan.ammoBins,targets,...(Object.keys(aims).length?{aims}:{})});
  a.torsoTwist=tw===2?0:tw;a.armsReversed=tw===2;a.fired=true;this.queue.shift();if(!this.queue.length)this.phase='resolve';
 }
 // AGoAC pp.15,21: the attacker chooses the order of attack rolls for their Mechs.
 // Keep each single-target salvo together and leave Red/no-fire declarations fixed.
 weaponDeclarationSequence(){let sequence=this.weaponRollSequence??this.orders.map((_,i)=>i);if(!Array.isArray(sequence)||sequence.length!==this.orders.length||new Set(sequence).size!==sequence.length||!sequence.every((j,i)=>Number.isInteger(j)&&j>=0&&j<this.orders.length&&(i===j||this.orders[i].a.side==='P'&&this.orders[j].a.side==='P'&&this.orders[i].ws.length>0&&this.orders[j].ws.length>0)))throw Error('Invalid weapon declaration sequence');return [...sequence];}
 orderedWeaponDeclarations(){return this.weaponDeclarationSequence().map(i=>this.orders[i]);}
 reorderWeaponDeclaration(index,delta){if(this.phase!=='resolve'||this.weaponRolls||![-1,1].includes(delta))throw Error('Weapon roll sequence locked or invalid');let sequence=this.weaponDeclarationSequence(),blue=sequence.filter(i=>this.orders[i].a.side==='P'&&this.orders[i].ws.length),at=blue.indexOf(index);if(at<0)throw Error('Only Blue firing salvos can be reordered');let other=blue[at+delta];if(other===undefined)return false;let j=sequence.indexOf(index),k=sequence.indexOf(other);[sequence[j],sequence[k]]=[sequence[k],sequence[j]];this.weaponRollSequence=sequence;return true;}
 prepareWeaponRolls(rollDice=roll){if(this.phase!=='resolve'||this.weaponRolls)throw Error('Weapon rolls already made or not ready');let dice=[],attacks=fireOrders(this.orderedWeaponDeclarations(),this.tiles,()=>{let r=rollDice();if(!Number.isInteger(r)||r<2||r>12)throw Error('Invalid weapon roll');dice.push(r);return r;},true);this.weaponRolls={dice,order:attacks.map((_,i)=>i)};return this.pendingWeaponAttacks();}
 pendingWeaponAttacks(){if(this.phase!=='resolve'||!this.weaponRolls)throw Error('No pending weapon rolls');let {dice,order}=this.weaponRolls,tape=weaponDiceTape(dice),attacks=fireOrders(this.orderedWeaponDeclarations(),this.tiles,tape.roll,true);tape.done();if(!validWeaponRollOrder(attacks,order))throw Error('Invalid weapon damage order');return order.map(i=>({...attacks[i],index:i}));}
 reorderWeaponRoll(index,delta){if(![-1,1].includes(delta))throw Error('Invalid weapon damage order');let attacks=this.pendingWeaponAttacks(),x=attacks.find(a=>a.index===index);if(!x||x.a.side!=='P'||!x.hits)throw Error('Only successful Blue attacks can be reordered');let group=attacks.filter(a=>a.a===x.a&&a.hits),i=group.indexOf(x),y=group[i+delta];if(!y)return false;let next=[...this.weaponRolls.order],j=next.indexOf(index),k=next.indexOf(y.index);[next[j],next[k]]=[next[k],next[j]];this.weaponRolls={...this.weaponRolls,order:next};return true;}
 resolveWeapons(interactive=false){if(this.phase!=='resolve')throw Error('Not ready');if(this.weaponRolls)this.pendingWeaponAttacks();this.phaseReplay=[];for(let u of this.alive())beginDamagePhase(u);let attacks;if(this.weaponRolls){let tape=weaponDiceTape(this.weaponRolls.dice),rolled=fireOrders(this.orderedWeaponDeclarations(),this.tiles,tape.roll);tape.done();attacks=this.weaponRolls.order.map(i=>rolled[i]);delete this.weaponRolls;}else attacks=fireOrders(this.orderedWeaponDeclarations(),this.tiles);delete this.weaponRollSequence;for(let x of attacks)if(!x.a.firedLocations.includes(x.w.l))x.a.firedLocations.push(x.w.l);
 let events=attacks.map(x=>{x.report=resolveAttack(x);for(let e of x.effects){if(/critical:|destroyed|explosion|unconscious/i.test(e))this.highlights.unshift(`${unitLabel(x.b)}: ${e} — ${unitLabel(x.a)} / ${x.v[0]}`);}return x.report;});
 for(let u of this.alive()){
  let before=visualState(u),sources=attacks.filter(x=>x.b===u&&(x.appliedDamage>0||x.causesPSR)),damage=u.phaseDamage,psr=u.phasePSR,auto=u.phaseAutoFall;finishDamagePSR(u,this.tiles);
  if(!before.prone&&u.prone){let by=sources.map(x=>`${unitLabel(x.a)} / ${x.v[0]}`).filter((x,i,a)=>a.indexOf(x)===i).join('; ');let reason=auto?'automatic fall from critical damage':damage>=20&&psr?'damage and critical piloting checks':damage>=20?'20+ damage piloting check':'critical damage piloting check';let report=`${unitLabel(u)} fell prone — ${reason} (${damage} phase damage)${by?'. Contributing hits: '+by:''}`;this.highlights.unshift(report);this.phaseReplay.push({a:u,b:u,before,after:visualState(u),report,fall:true});}
 }
 for(let u of this.units)for(let e of u.events.splice(0))events.push(`${unitLabel(u)}: ${e}`);this.log.unshift(...events.reverse(),`Round ${this.round} weapons resolved`);if(!this.alive('P').length||!this.alive('E').length){this.phase='heat';this.finishRound(undefined,interactive);return attacks;}this.phase='physical';this.physicalActivations=[];this.queue=phaseQueue(this.units,this.first);skipPhysical.call(this);return attacks;}

 physicalOptions(a){return physicalOptions(a,this.alive(a.side==='P'?'E':'P'),this.tiles);}
 
 commitPhysical(a,ids){if(this.phase!=='physical'||!this.alive().includes(a)||a.side!==this.queue[0]||a.physicalDone)throw Error('Invalid physical activation');let os=resolvePhysicalSelection(this.physicalOptions(a),ids);if(!os)throw Error('Invalid physical attack combination');this.physicalOrders.push(...os.map(({mods,raw,...order})=>order));a.physicalDone=true;this.physicalActivations?.push(a.id);this.queue.shift();skipPhysical.call(this);}
 resolvePhysicalPhase(interactive=false){if(this.phase!=='physicalResolve')throw Error('Physical attacks not ready');let r=resolvePhysical(this.physicalOrders,this.units,this.tiles);for(let x of r.attacks){for(let e of x.effects||[]){if(/critical:|destroyed|explosion|unconscious/i.test(e))this.highlights.unshift(`${unitLabel(x.b)}: ${e} — ${unitLabel(x.a)} / ${x.kick?'kick':'punch'}`);}}for(let x of r.falls)this.highlights.unshift(x.report);for(let u of this.units)for(let e of u.events.splice(0))r.events.push(`${unitLabel(u)}: ${e}`);this.log.unshift(...r.events.reverse(),`Round ${this.round} physical attacks resolved`);this.phase='heat';this.finishRound(undefined,interactive);return [...r.attacks,...r.falls];}
 
 finishRound(dice,interactive=false){if(this.phase!=='heat'||this.heatPending)throw Error('Heat Phase requires completed combat and no pending choice');return processRoundHeat.call(this,dice,interactive,0,0);}
 chooseHeatAmmo(type,dice){let p=this.heatPending,u=this.units.find(x=>x.id===p?.id);if(this.phase!=='heatChoice'||!u||u.dead||u.side!=='P'||!p.types.includes(type)||!heatAmmoTypes(u).includes(type))throw Error('Invalid heat ammunition choice');let i=this.units.indexOf(u),endStart=p.endStart??i;finishHeatAmmo(u,this.tiles,dice,type);delete this.heatPending;this.phase='heat';processRoundHeat.call(this,dice,true,i+1,endStart);}

 power(a,action,dice){if(this.phase!=='end'||!this.alive('P').includes(a))throw Error('Power actions require a living player unit in End Phase');let result=changePower(a,this.round,action,dice),report=`${unitLabel(a)}: ${result}`;this.log.unshift(report);this.highlights.unshift(report);return result;}
 // Compatibility helper for unattended simulations: all physical declarations use AI.
 resolve(){let attacks=this.resolveWeapons();while(this.phase==='physical'){let a=this.pending(this.queue[0])[0];this.commitPhysical(a,choosePhysical(a,this.alive(a.side==='P'?'E':'P'),this.tiles).map(o=>o.id));}if(this.phase==='physicalResolve')this.resolvePhysicalPhase();return attacks;} aiMove(a){if(this.phase!=='move'||!this.alive().includes(a)||a.side!==this.queue[0]||a.moved)throw Error('Invalid AI movement activation');while(a.prone&&!a.dead){let option=chooseStandMode(a,this.units,this.tiles);if(!option)break;let spent=a.standSpent;this.stand(a,option);if(!a.dead&&a.prone&&a.standSpent===spent)throw Error('AI stand attempt made no progress');}if(!a.dead)this.commitMove(chooseMove(a,this.units,this.tiles));} // Before committing a red salvo, ask the human defender to choose a split
 // path whenever the pair is a plausible firing opportunity. A blocked
 // choice may cause the attacker to select another target, as in AGoAC p.16.
 defenderLOSOptions(){let p=this.losPending,a=this.units.find(u=>u.id===p?.a),b=this.units.find(u=>u.id===p?.b);return a&&b?losCandidates(a,b,this.tiles):[];}
 chooseDefenderLOS(id){let p=this.losPending,a=this.units.find(u=>u.id===p?.a),b=this.units.find(u=>u.id===p?.b);if(this.phase!=='fire'||this.queue[0]!=='E'||!a||a!==this.pending('E')[0]||a.dead||a.fired||!b||b.dead||b.side!=='P'||a.side!=='E'||!losDetails(a,b,this.tiles).split||!this.defenderLOSOptions().some(c=>c.id===id)||losDetails(a,b,this.tiles).locked)throw Error('Invalid defender LOS choice');lockLOS(a,b,this.tiles,id);(this.losChoices??=[]).push({a:a.id,b:b.id,path:id});delete this.losPending;this.log.unshift(`${unitLabel(b)} chose split LOS against ${unitLabel(a)} (${losDetails(a,b,this.tiles).blocked?'blocked':'terrain +'+losDetails(a,b,this.tiles).modifier})`);}
 ai(interactive=false){if(this.losPending||!['move','fire','physical'].includes(this.phase)||this.queue[0]!=='E')return;let a=this.pending('E')[0];if(!a)throw Error('No pending Red activation');if(this.phase==='move')this.aiMove(a);else if(this.phase==='fire'){
  const targets=this.alive('P'),o=chooseTacticalFire(a,targets,this.tiles);
  if(interactive){let candidate=null,best=-Infinity;
   for(const b of targets){const info=losDetails(a,b,this.tiles);if(!info.split||info.locked)continue;
    const options=losCandidates(a,b,this.tiles);let score=Math.max(...options.filter(c=>!c.blocked).map(c=>withLOSPath(a,b,this.tiles,c.id,()=>{const f=chooseTacticalFire(a,targets,this.tiles);return firePlanTargets(f).includes(b)?f.combinedScore:-Infinity;})));
    if(firePlanTargets(o).includes(b))score=Math.max(score,o.combinedScore);
    if(score>0&&score>=o.combinedScore-1e-9&&score>best){candidate=b;best=score;}
   }
   candidate??=firePlanTargets(o).find(b=>{const l=losDetails(a,b,this.tiles);return l.split&&!l.locked;});
   if(candidate){this.losPending={a:a.id,b:candidate.id};return;}
  }
  if(o.groups){
   // Headless defenders use the existing conservative default; interactive
   // defenders have already chosen each ambiguous path, one prompt at a time.
   if(!interactive)for(const b of firePlanTargets(o))lockLOS(a,b,this.tiles);
   this.commitSplitFire(a,o.groups,o.b.id,o.tw,{},o.supportArm,o.ws);
  }else this.commitFire(a,o.b,o.ws,o.tw,o.aims,{},o.supportArm);
 }else if(this.phase==='physical')this.commitPhysical(a,choosePhysical(a,this.alive('P'),this.tiles).map(o=>o.id));}}

// Only normal combat resolution or a validated ammunition decision can enter this synchronous phase.
function processRoundHeat(dice,interactive,start,endStart){for(let i=start;i<this.units.length;i++){let u=this.units[i];if(u.dead)continue;let pending=endHeat(u,this.tiles,dice,interactive&&u.side==='P');if(pending){this.heatPending={id:u.id,...pending,endStart};this.phase='heatChoice';this.queue=[];return;}}// Complete all Heat Phase actions before any End Phase action. Legacy saves may have already processed a prefix.
 for(let i=endStart;i<this.units.length;i++)if(!this.units[i].dead)completeHeatUnit.call(this,this.units[i],dice);for(let u of this.units)for(let e of u.events.splice(0)){let report=`${unitLabel(u)}: ${e}`;this.log.unshift(report);if(/critical:|destroyed|explosion|falls prone|unconscious|reactor shutdown|reactor restarted/i.test(e))this.highlights.unshift(report+' — heat/end phase');}let outcome=battleOutcome(this.units);this.phase=outcome?'over':'end';if(outcome)this.log.unshift(`${outcome.label} — ${outcome.reason}`);this.queue=[];delete this.heatPending;}

function completeMovementActivation(u){u.moved=true;this.movementActivations?.push(u.id);this.queue.shift();if(!this.alive('P').length||!this.alive('E').length){let result=battleOutcome(this.units);this.phase='over';this.queue=[];this.log.unshift(`${result.label} — ${result.reason}`);return;}if(!this.queue.length){this.phase='fire';this.queue=phaseQueue(this.units,this.first);}}

function skipPhysical(){while(this.queue.length&&!this.pending(this.queue[0]).some(u=>this.physicalOptions(u).length)){let a=this.pending(this.queue[0])[0];a.physicalDone=true;this.physicalActivations?.push(a.id);this.queue.shift();}if(!this.queue.length)this.phase='physicalResolve';}

function completeHeatUnit(u,dice){if(!u.dead&&u.lifeSupportHits&&submerged(u,this.tiles.get(key(u.q,u.r)))){u.events.push('damaged life support: fully submerged');wound(u,1,dice);}recoverPilot(u,dice);u.armsReversed=false;u.torsoTwist=0;}
