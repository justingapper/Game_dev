import {planSplitSalvo,splitFireModifier} from './combat.mjs';
import {Game,phaseQueue,battleOutcome} from './game.mjs';
import {catalog,weapons} from './catalog.mjs';
import {makeUnit,loc,lockLOS,needsAmmo,heatAmmoTypes,losDetails,losCandidates,shotDetails,validOrientation} from './combat.mjs';
import {key,heatEffects,validTerrainLevel} from './engine.mjs';
import {legalPhysicalSet,physicalOption} from './physical.mjs';
export const SAVE_KEY='bt-tactical-checkpoint-v1';
const phases=['move','fire','resolve','physical','physicalResolve','heatChoice','end','over'];
// Committed state only. Orders contain object references; restore them to the
// canonical units rather than retaining detached JSON copies.
export function checkpoint(g){
 return JSON.stringify({schema:1,round:g.round,phase:g.phase,first:g.first,queue:g.queue,...(g.phase==='move'&&g.movementActivations!==undefined?{movementActivations:g.movementActivations}:{}),tiles:[...g.tiles],units:g.units,log:g.log,highlights:g.highlights,...(['fire','resolve'].includes(g.phase)&&g.losChoices?.length?{losChoices:g.losChoices}:{}),...(g.losPending?{losPending:g.losPending}:{}),...(g.phase==='heatChoice'?{heatPending:g.heatPending}:{}),...(g.weaponRolls?{weaponRolls:g.weaponRolls}:{}),...(g.weaponRollSequence?{weaponRollSequence:g.weaponRollSequence}:{}),orders:g.orders.map(({a,b,ws,tw,aims,ammoBins,targets})=>({a:a.id,b:b?.id??null,ws,tw,...(targets?{targets:Object.fromEntries(Object.entries(targets).map(([j,u])=>[j,u.id]))}:{}),...(ammoBins!==undefined?{ammoBins}:{}),...(aims?{aims}:{})})),...(['physical','physicalResolve'].includes(g.phase)&&g.physicalActivations!==undefined?{physicalActivations:g.physicalActivations}:{}),physicalOrders:g.physicalOrders.map(({a,b,...o})=>({...o,a:a.id,b:b.id}))});
}
export function restoreCheckpoint(raw){
 const s=JSON.parse(raw),fail=()=>{throw Error('Incompatible or damaged battle save');};
 if(!s||s.schema!==1||!phases.includes(s.phase)||!Number.isSafeInteger(s.round)||s.round<1||!['P','E'].includes(s.first)||!Array.isArray(s.queue)||s.queue.some(x=>!['P','E'].includes(x))||!Array.isArray(s.tiles)||s.tiles.length!==544||!Array.isArray(s.units)||![6,8,10].includes(s.units.length)||!Array.isArray(s.orders)||!Array.isArray(s.physicalOrders)||!Array.isArray(s.log)||!Array.isArray(s.highlights)||[...s.log,...s.highlights].some(x=>typeof x!=='string'||/[<>]/.test(x)))fail();
 const tiles=new Map(s.tiles);if(tiles.size!==544||[...tiles].some(([k,h])=>!h||k!==key(h.q,h.r)||!Number.isInteger(h.q)||!Number.isInteger(h.r)||h.r<0||h.r>=16||!Number.isInteger(h.c)||h.c<0||h.c>=34||h.q!==h.c-Math.floor(h.r/2)||!['clear','woods','heavy','water','rough','rubble'].includes(h.terrain)||!validTerrainLevel(h)))fail();
 const byId=new Map(s.units.map(u=>[u.id,u]));if(byId.size!==s.units.length||s.units.filter(u=>u.side==='P').length!==s.units.length/2)fail();
 // All playable checkpoints use one complete indexed lance per side.
 for(const side of ['P','E'])for(let i=0;i<s.units.length/2;i++)if(!byId.has(side+i))fail();
 // Validate saved equipment against the same record-sheet template used for deployment.
 // Damage may reduce capacity but cannot alter a chassis, mount or critical slot.
 const integer=(n,max=Number.MAX_SAFE_INTEGER)=>Number.isSafeInteger(n)&&n>=0&&n<=max;
 for(const u of s.units){
  if(!u||!['P','E'].includes(u.side)||!Number.isInteger(u.i)||u.i<0||u.i>=5||u.id!==u.side+u.i||!tiles.has(key(u.q,u.r))||!Number.isInteger(u.q)||!Number.isInteger(u.r)||!integer(u.face,5)||!integer(u.heat)||!['LA','RA'].includes(u.supportArm)||!['hold','walk','run','jump'].includes(u.mode))fail();
  const n=catalog.findIndex(c=>c[0]===u.name&&c[1]===u.tons&&c[10]>0);if(n<0)fail();
  const base=makeUnit(n,u.side,u.i,u.q,u.r);
  if(['walk','bv','page'].some(k=>u[k]!==base[k])||!integer(u.jump,base.jump)||!integer(u.cool,base.cool))fail();
  if(!['armor','rear','st'].every(k=>Array.isArray(u[k])&&u[k].length===8&&u[k].every((v,i)=>integer(v,base[k][i]))))fail();
  if(!Array.isArray(u.weap)||u.weap.length!==base.weap.length||u.weap.some((w,j)=>!w||['w','l','b','j'].some(k=>w[k]!==base.weap[j][k])||typeof w.broken!=='boolean'))fail();
  if(!Array.isArray(u.ammo)||u.ammo.length!==base.ammo.length||u.ammo.some((a,i)=>!a||a.w!==base.ammo[i].w||a.l!==base.ammo[i].l||!integer(a.n,base.ammo[i].n)))fail();
  if(!Array.isArray(u.slots)||u.slots.length!==8||u.slots.some((row,i)=>!Array.isArray(row)||row.length!==base.slots[i].length||row.some((slot,j)=>{let original=base.slots[i][j];return original===null?slot!==null:!slot||['label','weapon','ammo'].some(k=>slot[k]!==original[k])||typeof slot.hit!=='boolean';})))fail();
  if(!Array.isArray(u.legHits)||u.legHits.length!==2||u.legHits.some(h=>!Array.isArray(h)||new Set(h).size!==h.length||h.some(x=>!['Hip','Upper Leg Actuator','Lower Leg Actuator','Foot Actuator'].includes(x))))fail();
  if(!['steps','standSpent','standHeat','pilotWounds','engineHits','gyroHits','sensorHits','lifeSupportHits'].every(k=>integer(u[k]))||u.pilotWounds>6||u.engineHits>3||u.gyroHits>2||u.sensorHits>2||u.lifeSupportHits>2)fail();
  if(!['dead','prone','shutdown','unconscious'].every(k=>typeof u[k]==='boolean')||!Array.isArray(u.events)||u.events.some(x=>typeof x!=='string'||/[<>]/.test(x)))fail();
 }
 // Living units may not share a final hex in this implementation. Destroyed
 // units are not occupancy blockers and may share a hex with a survivor.
 const occupied=new Set();for(const u of s.units.filter(u=>!u.dead)){
  const k=key(u.q,u.r);if(occupied.has(k))fail();occupied.add(k);
  if(u.round!==s.round||!['moved','fired','physicalDone','freeFacing','armsReversed'].every(k=>typeof u[k]==='boolean')||![null,'walk','run'].includes(u.standMode))fail();
  // Fire locations govern physical attack eligibility, and pending heat must
  // remain a nonnegative integer. Reactor markers are round-bound.
  if(!Array.isArray(u.firedLocations)||new Set(u.firedLocations).size!==u.firedLocations.length||u.firedLocations.some(l=>!loc.includes(l))||u.added!==undefined&&!integer(u.added,u.weap.reduce((sum,w)=>sum+weapons[w.w][2],0))||![-1,0,1].includes(u.torsoTwist))fail();
  if(!['voluntaryShutdownRound','restartAttemptRound'].every(k=>u[k]===null||integer(u[k],s.round)&&u[k]>0)||u.voluntaryShutdownRound!==null&&!u.shutdown)fail();
  // Recovery is legal only for a pilot unconscious before this round.
  if(u.unconsciousRound!==undefined&&(!integer(u.unconsciousRound,s.round)||u.unconsciousRound<1)||u.unconscious&&(!u.unconsciousRound||u.pilotWounds<1||u.pilotWounds>=6))fail();
  if(['move','fire','resolve'].includes(s.phase)&&(u.firedLocations.length||u.added))fail();
 }
 // Match the mirrored deployment rule, independent of subsequent casualties.
 for(let i=0;i<s.units.length/2;i++)if(byId.get('P'+i).name!==byId.get('E'+i).name)fail();
 // A terminal checkpoint must have a genuine scenario outcome. The End
 // Phase cannot be used to bypass outstanding heat or restart an ended battle.
 const outcome=battleOutcome(s.units);
 if(s.phase==='over'&&!outcome||s.phase==='end'&&(outcome||s.units.some(u=>!u.dead&&((u.added??0)!==0||u.standHeat!==0||u.torsoTwist!==0||u.armsReversed))))fail();
 const get=id=>{if(!byId.has(id))fail();return byId.get(id);};
 const orders=s.orders.map(o=>{const a=get(o.a),b=o.b===null?null:get(o.b);if(!Array.isArray(o.ws)||new Set(o.ws).size!==o.ws.length||o.ws.some(j=>!Number.isInteger(j)||!a.weap[j])||![-1,0,1,2].includes(o.tw)||b&&b.side===a.side||o.ws.length&&!b)fail();if(o.aims!==undefined&&(!o.aims||typeof o.aims!=="object"||Array.isArray(o.aims)||Object.keys(o.aims).some(j=>!o.ws.includes(Number(j))||String(Number(j))!==j||!["H","CT","LT","RT","LA","RA","LL","RL"].includes(o.aims[j]))))fail();if(o.ammoBins!==undefined){let m=o.ammoBins;if(!m||typeof m!=='object'||Array.isArray(m)||Object.keys(m).some(j=>String(Number(j))!==j||!o.ws.includes(Number(j))||!needsAmmo(a.weap[j])||!Number.isInteger(m[j])||a.ammo[m[j]]?.w!==a.weap[j].w)||o.ws.some(j=>needsAmmo(a.weap[j])&&!Object.hasOwn(m,j)))fail();}let targets;if(o.targets!==undefined){if(!o.targets||typeof o.targets!=='object'||Array.isArray(o.targets)||!o.ammoBins||Object.keys(o.targets).length!==o.ws.length||Object.keys(o.targets).some(j=>String(Number(j))!==j||!o.ws.includes(Number(j))))fail();targets=Object.fromEntries(Object.entries(o.targets).map(([j,id])=>[j,get(id)]));const distinct=new Set(Object.values(targets));if(distinct.size<2||!distinct.has(b)||[...distinct].some(u=>u.side===a.side))fail();}return {a,b,ws:o.ws,tw:o.tw,...(targets?{targets}:{}),...(o.ammoBins!==undefined?{ammoBins:o.ammoBins}:{}),...(o.aims?{aims:o.aims}:{})};});
 const physicalOrders=s.physicalOrders.map(o=>{const a=get(o.a),b=get(o.b);if(a.side===b.side||!['LA','RA','LL','RL'].includes(o.limb)||!Number.isFinite(o.tn)||!Number.isFinite(o.damage))fail();return {...o,a,b};});
 // A restored declaration must represent a single activation, never a second
 // free salvo or duplicate limb attack. Resolved orders remain historical:
 // only compare physical geometry while damage has not yet been applied.
 if(new Set(orders.map(o=>o.a)).size!==orders.length||orders.some(o=>!o.a.fired))fail();
 // Every legal declared shot generates heat and prevents physical use of its
 // firing limb even when the attack misses. Compare sets, not ordering,
 // because successful attacks may have been reordered before damage.
 if(['physical','physicalResolve'].includes(s.phase))for(const u of s.units.filter(u=>!u.dead)){
  const fired=(orders.find(o=>o.a===u)?.ws??[]).map(j=>u.weap[j]),mounts=new Set(fired.map(w=>w.l)),heat=fired.reduce((n,w)=>n+weapons[w.w][2],0);
  if(u.firedLocations.length!==mounts.size||u.firedLocations.some(l=>!mounts.has(l))||(u.added??0)!==heat)fail();
 }
 if(s.phase==='move'&&(orders.length||physicalOrders.length)||['fire','resolve'].includes(s.phase)&&physicalOrders.length)fail();
 const physicalGroups=new Map();
 for(const o of physicalOrders){if(!o.a.physicalDone||o.id!==`${o.limb}:${o.b.id}`||!Number.isInteger(o.tn)||o.tn<2||o.tn>12||!Number.isInteger(o.damage)||o.damage<0||!['normal','punch','kick'].includes(o.hitTable)||typeof o.protectsLegs!=='boolean')fail();if(!physicalGroups.has(o.a))physicalGroups.set(o.a,[]);physicalGroups.get(o.a).push(o);
  if(['physical','physicalResolve'].includes(s.phase)){let expected=physicalOption(o.a,o.b,o.limb,tiles);if(!expected||['tn','damage','kick','hitTable','protectsLegs'].some(k=>o[k]!==expected[k]))fail();}
 }
 if([...physicalGroups.values()].some(os=>!legalPhysicalSet(os)))fail();
 const active=['move','fire','physical'].includes(s.phase),flag={move:'moved',fire:'fired',physical:'physicalDone'}[s.phase];
 if(active){for(const side of ['P','E'])if(s.queue.filter(x=>x===side).length!==s.units.filter(u=>u.side===side&&!u.dead&&!u[flag]).length)fail();if(!s.queue.length)fail();}else if(s.queue.length)fail();
 // Movement casualties consume their original initiative slot, even on a
 // fatal standing attempt. Reconstruct the starting cohort from current-round
 // participants: living units and any unit destroyed during this movement phase.
 if(s.movementActivations!==undefined){
  if(s.phase!=='move'||!Array.isArray(s.movementActivations))fail();
  const ids=s.movementActivations,cohort=s.units.filter(u=>!u.dead||u.round===s.round&&u.moved===true);
  const expected=phaseQueue(cohort.map(u=>({...u,dead:false})),s.first);
  const actual=[...ids.map(id=>byId.get(id)?.side),...s.queue];
  if(ids.length>cohort.length||new Set(ids).size!==ids.length||ids.some(id=>{let u=byId.get(id);return !u||!cohort.includes(u)||u.moved!==true||u.round!==s.round;})||cohort.some(u=>u.moved!==ids.includes(u.id))||actual.length!==expected.length||actual.some((side,i)=>side!==expected[i]))fail();
 }
 if(s.phase==='heatChoice'){let p=s.heatPending,u=byId.get(p?.id);if(!u||u.dead||u.side!=='P'||!Array.isArray(p.types)||p.types.length<2||JSON.stringify(p.types)!==JSON.stringify(heatAmmoTypes(u))||![4,6,8].includes(p.tn)||!Number.isInteger(p.roll)||p.roll<2||p.roll>=p.tn)fail();
  // Heat was already applied before the prompt; the recorded failed check
  // must match the current scale. Heat-induced shutdown falls may have
  // damaged life support AFTER the legacy pre-shutdown forecast was recorded.
  // Actual end-of-heat wounds are recalculated after all heat damage.
  // v0.70 defers End Phase for all units. Legacy saves already completed
  // the prefix before the pending unit, so an absent cursor remains valid.
  if(p.endStart!==undefined&&(!Number.isInteger(p.endStart)||p.endStart<0||p.endStart>s.units.indexOf(u)))fail();
  if(s.units.slice(0,s.units.indexOf(u)).some(x=>!x.dead&&(x.added!==0||x.standHeat!==0)))fail();
  // Heat explosion resolution resumes the current damage phase. Missing or
  // malformed counters could silently suppress the explosion PSR or transfer criticals.
  if(!integer(u.phaseDamage)||!integer(u.phasePSR)||typeof u.phaseAutoFall!== 'boolean'||!Array.isArray(u.critStart)||u.critStart.length!==8||u.critStart.some(x=>typeof x!=='boolean')||!Array.isArray(u.phaseLegHits)||u.phaseLegHits.length!==2||u.phaseLegHits.some((h,i)=>!Array.isArray(h)||new Set(h).size!==h.length||h.some(x=>!u.legHits[i].includes(x))))fail();
  const priorLife=u.lifeSupportHits-u.events.filter(e=>e==='H critical: Life Support').length,life=priorLife>0&&u.heat>=15?(u.heat>=26?2:1):0;
  if(p.tn!==heatEffects(u.heat).ammo||![`heat ammunition check ${p.roll}/${p.tn}`,`heat ammunition check ${p.roll}/${p.tn}: failed`].includes(u.events.at(-1))||u.added!==0||u.standHeat!==0||p.life!==life)fail();
 }else if(s.heatPending!==undefined)fail();
 if(s.phase==='physicalResolve'&&s.units.some(u=>!u.dead&&!u.physicalDone))fail();
 // Physical declarations are simultaneous, so no living unit disappears
 // between the start of the phase and resolution. Passes are not recorded:
 // match attack groups as a subsequence of the completed initiative prefix.
 if(['physical','physicalResolve'].includes(s.phase)){
  const expected=phaseQueue(s.units,s.first),done=expected.length-s.queue.length;
  if(done<0||s.queue.some((side,i)=>side!==expected[done+i]))fail();
  let cursor=0,last=null;const seen=new Set();
  for(const o of physicalOrders){
   if(o.a.dead||o.b.dead)fail();
   if(o.a===last)continue;
   if(seen.has(o.a))fail();seen.add(o.a);last=o.a;
   while(cursor<done&&expected[cursor]!==o.a.side)cursor++;
   if(cursor>=done)fail();cursor++;
  }
 }

 // New saves record every physical activation, even an automatic or explicit pass.
 // Legacy saves retain the weaker subsequence validation above until next round.
 if(s.physicalActivations!==undefined){
  if(!['physical','physicalResolve'].includes(s.phase)||!Array.isArray(s.physicalActivations))fail();
  const expected=phaseQueue(s.units,s.first),done=expected.length-s.queue.length,ids=s.physicalActivations;
  if(ids.length!==done||new Set(ids).size!==ids.length||ids.some((id,i)=>{let u=byId.get(id);return !u||u.dead||!u.physicalDone||u.side!==expected[i];})||s.units.some(u=>!u.dead&&u.physicalDone!==ids.includes(u.id)))fail();
  const grouped=ids.flatMap(id=>physicalGroups.get(byId.get(id))??[]);
  if(grouped.length!==physicalOrders.length||grouped.some((o,i)=>o!==physicalOrders[i]))fail();
 }
 const g=Object.assign(Object.create(Game.prototype),{round:s.round,phase:s.phase,first:s.first,queue:s.queue,tiles,units:s.units,log:s.log,highlights:s.highlights,orders,physicalOrders,...(s.movementActivations!==undefined?{movementActivations:s.movementActivations}:{}),...(s.physicalActivations!==undefined?{physicalActivations:s.physicalActivations}:{}),phaseReplay:[],...(s.heatPending?{heatPending:s.heatPending}:{})});
 // Restore explicit choices before automatic declaration locks. A human
 // can choose only an unlocked pair, so these sets cannot conflict in a valid save.
 g.losChoices=[];
 if(s.losChoices!==undefined){if(!['fire','resolve'].includes(s.phase)||!Array.isArray(s.losChoices)||s.losChoices.length>25)fail();for(let c of s.losChoices){if(!c||typeof c.path!=='string')fail();let a=get(c.a),b=get(c.b);if(a.side!=='E'||b.side!=='P'||a.dead||b.dead||losDetails(a,b,tiles).locked||!losCandidates(a,b,tiles).some(x=>x.id===c.path)||!losDetails(a,b,tiles).split)fail();lockLOS(a,b,tiles,c.path);g.losChoices.push(c);}}
 if(['fire','resolve'].includes(g.phase))for(const o of orders)if(o.b&&o.ws.length)for(const b of new Set(o.targets?Object.values(o.targets):[o.b]))lockLOS(o.a,b,tiles);
 // Before damage, every activation must have exactly one declaration, including
 // a pass. Ammo was spent at commit, so check legality with the reserved shot.
 // Do not recalculate historical attacks after the damage phase changes geometry.
 if(['fire','resolve'].includes(g.phase)){
  // No casualties occur during declarations. The stored prefix and remaining
  // queue must reproduce initiative order, including unequal-lance batches.
  const expected=phaseQueue(g.units,g.first),actual=[...orders.map(o=>o.a.side),...g.queue];
  if(actual.length!==expected.length||actual.some((side,i)=>side!==expected[i]))fail();
  if(g.alive().some(u=>Boolean(u.fired)!==orders.some(o=>o.a===u))||orders.some(o=>o.a.dead||o.b?.dead||!validOrientation(o.a,o.tw)||o.a.torsoTwist!==(o.tw===2?0:o.tw)||o.a.armsReversed!==(o.tw===2)||o.ws.some(j=>{const b=o.targets?.[j]??o.b,d=shotDetails(o.a,b,o.a.weap[j],tiles,o.tw,o.aims?.[j]??null,true);return d.tn>12||o.targets&&d.raw+splitFireModifier(o.a,b,o.b.id,o.tw)>12;})))fail();
 }
 // Reconstitute reserved ammo only in a shadow unit; revalidate the entire
 // split declaration, including primary eligibility and shared bin capacity.
 if(['fire','resolve'].includes(g.phase))for(const o of orders.filter(o=>o.targets)){
  const shadow={...o.a,ammo:o.a.ammo.map(x=>({...x}))};for(const i of Object.values(o.ammoBins))shadow.ammo[i].n++;
  const template=makeUnit(catalog.findIndex(c=>c[0]===o.a.name),o.a.side,o.a.i,o.a.q,o.a.r);
  if(shadow.ammo.some((bin,i)=>bin.n>template.ammo[i].n))fail();
  const groups=[...new Set(Object.values(o.targets))].map(b=>({b,ws:o.ws.filter(j=>o.targets[j]===b),aims:Object.fromEntries(Object.entries(o.aims??{}).filter(([j])=>o.targets[j]===b))}));
  try{planSplitSalvo(shadow,groups,o.b.id,tiles,o.tw,o.ammoBins);}catch{fail();}
 }
 if(s.losPending!==undefined){let p=s.losPending;if(!p||s.phase!=='fire'||s.queue[0]!=='E')fail();let a=get(p.a),b=get(p.b);if(a!==g.pending('E')[0]||a.dead||a.fired||b.side!=='P'||b.dead||!losDetails(a,b,tiles).split||losDetails(a,b,tiles).locked)fail();g.losPending={a:a.id,b:b.id};}
 if(s.weaponRollSequence!==undefined){if(s.phase!=='resolve'||!Array.isArray(s.weaponRollSequence))fail();g.weaponRollSequence=s.weaponRollSequence;try{g.weaponDeclarationSequence();}catch{fail();}}
 if(s.weaponRolls!==undefined){if(s.phase!=='resolve'||!s.weaponRolls||typeof s.weaponRolls!=='object'||Array.isArray(s.weaponRolls)||s.weaponRolls.dice?.length>200||s.weaponRolls.order?.length>100)fail();g.weaponRolls=s.weaponRolls;try{g.pendingWeaponAttacks();}catch{fail();}}
 return g;
}
