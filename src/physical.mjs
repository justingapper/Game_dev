import {distance,key,immobile,targetModifier,odds,terrainLevel} from './engine.mjs';
import {loc,heading,cover,firingArc,attackZone,damageAt,applyDamage,beginDamagePhase,finishDamagePSR,roll,d6,table,waterDepth,submerged,losLevel,unitLabel,visualState} from './combat.mjs';
// AGoAC 1st SLDF, pp. 25, 28–29; only punches and kicks here.
const punchTable={front:[4,2,1,3,5,0],left:[2,2,1,4,4,0],right:[3,3,1,5,5,0]};
export function physicalOption(a,b,limb,tiles){
 if(!a||!b||a===b||a.side===b.side||b.dead||immobile(a)||a.prone||distance(a,b)!==1)return null;
 let i=loc.indexOf(limb),kick=i===6||i===7;if(!kick&&i!==4&&i!==5)return null;
 if(!a.st[i]||!kick&&a.armsReversed||a.firedLocations?.includes(limb))return null;
 let from=tiles.get(key(a.q,a.r)),to=tiles.get(key(b.q,b.r));if(!from||!to)return null;let delta=terrainLevel(to)-terrainLevel(from);
 if(Math.abs(delta)>1||kick&&delta>0||!kick&&delta<0||b.prone&&(kick?delta!==0:delta!==1))return null;
 let arc=firingArc(a,b,a.face+(kick?0:a.torsoTwist||0));
 if(arc!=='front'&&(kick||arc!==(i===4?'left':'right')))return null;
 let row=a.slots[i],bad=label=>!row.some(s=>s?.label===label&&!s.hit),damage,mod=0;
 if(kick){if(!a.st[6]||!a.st[7]||a.slots.slice(6).some(r=>r.some(s=>s?.label==='Hip'&&s.hit)))return null;
 // Publisher SLDF attack modifier table applies leg actuator damage to all kicks.
 let leg=a.slots.slice(6).flat().filter(s=>s?.hit),n=leg.filter(s=>['Upper Leg Actuator','Lower Leg Actuator'].includes(s.label)).length;mod=2*n+leg.filter(s=>s.label==='Foot Actuator').length;damage=Math.floor(a.tons/5/2**n);
 }else{if(bad('Shoulder'))return null;let n=['Upper Arm Actuator','Lower Arm Actuator'].filter(bad).length;mod=2*n+Number(bad('Hand Actuator'));damage=Math.max(1,Math.floor(Math.ceil(a.tons/10)/2**n));}
 let hitTable=b.prone?'normal':kick?(delta===-1?'punch':'kick'):(delta===1?'kick':'punch');
 // Fully submerged prone targets: only a kick entirely below water is supported.
 if(submerged(b,to)&&!(submerged(a,from)||kick&&waterDepth(from)===1))return null;
 let partial=!b.prone&&waterDepth(to)===1&&hitTable!=='punch';let c=(to.terrain==='woods'?1:to.terrain==='heavy'?2:0)+Number(partial);let protectsLegs=partial&&losLevel(a,from)===losLevel(b,to)&&hitTable!=='kick';
 // Use the same modifier ledger for declaration, AI and the player-facing forecast.
 let mods=[['Piloting',5],['Kick base',kick?-2:0],['Attacker movement',({hold:0,walk:1,run:2,jump:3}[a.mode]||0)],['Target movement',targetModifier(b.steps,false)],['Target jumped',Number(b.mode==='jump')],['Target immobile',immobile(b)?-4:0],['Target prone',b.prone?-2:0],['Target woods',c-Number(partial)],['Water partial cover',Number(partial)],['Actuator damage / missing',mod]];
 let raw=mods.reduce((sum,m)=>sum+m[1],0),tn=Math.max(2,raw);
 return {a,b,limb,kick,damage,tn,hitTable,protectsLegs,mods,raw,id:`${limb}:${b.id}`};
}
export function physicalOptions(a,targets,tiles){return targets.flatMap(b=>['LA','RA','LL','RL'].map(l=>physicalOption(a,b,l,tiles)).filter(o=>o&&o.tn<=12));}
export function legalPhysicalSet(os){return Array.isArray(os)&&os.length<=2&&os.every(o=>o&&['LA','RA','LL','RL'].includes(o.limb)&&o.kick===['LL','RL'].includes(o.limb))&&new Set(os.map(o=>o.limb)).size===os.length&&(!os.some(o=>o.kick)||os.length===1);}
// Resolve against current legal options once. Reject stale or malformed selections atomically.
export function resolvePhysicalSelection(options,ids){if(!Array.isArray(ids)||ids.length>2||ids.some(id=>typeof id!=='string'))return null;let byId=new Map(options.map(o=>[o.id,o])),os=ids.map(id=>byId.get(id));return legalPhysicalSet(os)?os:null;}
// AGoAC p.25: underwater locations take half damage, rounded down. Use
// this same calculation for actual hits and conditional-on-hit forecasts.
export function physicalDamageAt(o,i,tiles){let tile=tiles.get(key(o.b.q,o.b.r));if(o.protectsLegs&&i>=6)return {damage:0,reason:'partial cover'};if(submerged(o.b,tile)||waterDepth(tile)===1&&i>=6)return {damage:Math.floor(o.damage/2),reason:'underwater location'};return {damage:o.damage,reason:null};}
function physicalHitLocation(o,arc,d){return o.hitTable==='normal'?table[arc][d-2]:o.hitTable==='punch'?punchTable[arc][d-1]:arc==='left'?6:arc==='right'?7:d<=3?7:6;}
export function physicalForecast(o,tiles){let zone=attackZone(o.a,o.b),arc=zone==='rear'?'front':zone,damages=[],reasons=new Set();let add=d=>{let x=physicalDamageAt(o,physicalHitLocation(o,arc,d),tiles);damages.push(x.damage);if(x.reason)reasons.add(x.reason);};if(o.hitTable==='normal'){for(let a=1;a<=6;a++)for(let b=1;b<=6;b++)add(a+b);}else for(let d=1;d<=6;d++)add(d);return {min:Math.min(...damages),max:Math.max(...damages),mean:damages.reduce((s,x)=>s+x,0)/damages.length,reasons:[...reasons]};}
export function choosePhysical(a,targets,tiles){let os=physicalOptions(a,targets,tiles),value=o=>odds(o.tn)*(physicalForecast(o,tiles).mean+(o.kick?2:0))-(o.kick?1-odds(o.tn):0),sets=[[],...os.map(o=>[o])];for(let l of os.filter(o=>o.limb==='LA'))for(let r of os.filter(o=>o.limb==='RA'))sets.push([l,r]);return sets.sort((a,b)=>b.reduce((s,o)=>s+value(o),0)-a.reduce((s,o)=>s+value(o),0))[0];}
const limbLabel=l=>({LA:'left arm',RA:'right arm',LL:'left leg',RL:'right leg'}[l]||l);
export function resolvePhysical(orders,units,tiles,dice={roll,die:d6}){
 for(let u of units.filter(u=>!u.dead))beginDamagePhase(u);
 // BMM pp.32, 40–41: make all attack rolls before damage; resolve
 // each hit location and its complete damage/critical effects before the next.
 // Preserve the original attack directions and options so damage cannot cancel
 // any already-declared attack in this phase.
 let attacks=orders.map(o=>{let r=dice.roll(),zone=attackZone(o.a,o.b),arc=zone==='rear'?'front':zone;return {...o,r,arc,rear:zone==='rear',i:null,hit:null,locationRoll:null};});
 let events=[];for(let o of attacks){let {a,b,r,tn,kick,rear}=o;let name=kick?'kick':'punch';o.before=visualState(b);o.appliedDamage=0;o.effects=[];if(r<tn){if(kick)a.phasePSR++;o.after=visualState(b);o.report=`${unitLabel(a)} ${name} → ${unitLabel(b)}: misses (${r}/${tn}; ${limbLabel(o.limb)})`;events.push(o.report);continue;}
 o.locationRoll=o.hitTable==='normal'?dice.roll():dice.die();if(o.hitTable==='normal')o.hit=o.locationRoll;o.i=physicalHitLocation(o,o.arc,o.locationRoll);let {i,hit}=o;let pre=b.phaseDamage||0,priorEvents=b.events.length;
 if(kick)b.phasePSR++;let damage=o.damage,label;
 let adjustment=physicalDamageAt(o,i,tiles);damage=adjustment.damage;damageAt(b,i,damage,rear,dice,false,hit===2);label=loc[i];
 o.appliedDamage=(b.phaseDamage||0)-pre;o.effects=b.events.slice(priorEvents);o.after=visualState(b);o.report=`${unitLabel(a)} ${name} → ${unitLabel(b)}: ${o.appliedDamage} applied damage (${label}, ${r}/${tn}; ${limbLabel(o.limb)}; ${o.hitTable} location ${o.locationRoll} → ${label})${adjustment.reason?` · ${o.damage} base → ${damage} (${adjustment.reason})`:""}`;events.push(o.report);
 }
 let falls=[];for(let u of units.filter(u=>!u.dead)){let before=visualState(u);finishDamagePSR(u,tiles,dice);if(!before.prone&&u.prone){let sources=attacks.filter(x=>x.b===u&&x.r>=x.tn&&(x.kick||x.appliedDamage>0)||x.a===u&&x.kick&&x.r<x.tn).map(x=>x.a===u?`own missed kick against ${unitLabel(x.b)}`:`${unitLabel(x.a)} / ${x.kick?'kick':'punch'}`);let report=`${unitLabel(u)} fell prone — physical phase piloting check${sources.length?'. Contributing attacks: '+[...new Set(sources)].join('; '):''}`;falls.push({a:u,b:u,before,after:visualState(u),report,fall:true});}}return {attacks,events,falls};
}
