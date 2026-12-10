import {physicalOptions,legalPhysicalSet,choosePhysical,resolvePhysical} from './physical.mjs';
import {distance,dirs,heatEffects,targetModifier,odds,moveHeat,projectedHeat,paths,MoveOrder,key,movement,terrainDepth,terrainPSR,immobile} from './engine.mjs';
import {catalog,structure,weapons} from './catalog.mjs';
import {loc,roll,makeUnit,heading,line,cover,shotNumber,bestTwist,applyDamage,fireOrders,resolveAttack,endHeat,cluster,beginDamagePhase,finishDamagePSR,checkPSR,attemptStand,standCost,recoverPilot,wound,clearLOSLocks,lockLOS,losDetails,legHitProbability,unitLabel,visualState,orientations,validOrientation,validateSalvo,submerged,damagedMovementChecks,changePower,aimLocations,attackZone,table,planAmmo,needsAmmo,heatAmmoTypes,finishHeatAmmo,losCandidates,withLOSPath,pilotTN} from './combat.mjs';
export function expected(w,tn,a,b,tiles){let v=weapons[w.w],h=v[7]?cluster[v[7]].reduce((s,n,i)=>s+n*(6-Math.abs(7-(i+2)))/36,0):1;return odds(tn)*v[1]*h*(a&&b&&tiles&&losDetails(a,b,tiles).partial?1-legHitProbability(a,b,tiles):1);}
// AI heuristic only: reward exposing internals and disabling valuable components.
// Combat resolution, legal aims and dice probabilities are unchanged.
function aimUtility(b,i,damage,zone){let armor=zone==='rear'&&i>=1&&i<=3?b.rear[i]:b.armor[i],internal=b.st[i];if(!internal)return damage;let importance=i<=1?1.6:i<=3?1:.5;return damage+importance*(Math.min(internal,Math.max(0,damage-armor))*.5+(damage>=armor+internal?damage*.65:0));}
export function fireChoice(a,b,w,tiles,tw){let tn=shotNumber(a,b,w,tiles,tw),score=expected(w,tn,a,b,tiles),best={x:w,tn,aim:null,score};if(!immobile(b)||weapons[w.w][7]||tn===99&& !aimLocations(a,b,w,tiles).length)return best;
 let options=aimLocations(a,b,w,tiles);if(!options.length)return best;let info=losDetails(a,b,tiles),zone=attackZone(a,b,info.path),row=table[zone==='rear'?'front':zone],d=weapons[w.w][1],weights=row.map((i,j)=>6-Math.abs(5-j)),sum=0,mass=0;
 for(let j=0;j<row.length;j++){if(info.partial&&row[j]>=6)continue;sum+=weights[j]*aimUtility(b,row[j],d,zone);mass+=weights[j];}
 best.score=odds(tn)*sum/36;let fallback=sum/mass;
 for(let aim of options){let i=loc.indexOf(aim);if(!b.st[i])continue;let atn=shotNumber(a,b,w,tiles,tw,aim);if(atn>12)continue;let value=odds(atn)*(16*aimUtility(b,i,d,zone)+20*fallback)/36;if(value>best.score+1e-9||Math.abs(value-best.score)<1e-9&&best.aim===null&&aim==='CT')best={x:w,tn:atn,aim,score:value};}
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
export function chooseFire(a,targets,tiles){let best={score:-Infinity,a,b:null,ws:[],tw:0,aims:{}};for(let b of targets)for(let tw of orientations(a)){let s=optimizeSalvo(a,a.weap.map(x=>fireChoice(a,b,x,tiles,tw)),tiles.get(key(a.q,a.r))),ws=s.items.map(c=>c.x.j),aims={};for(let c of s.items)if(c.aim!==null)aims[c.x.j]=c.aim;if(s.score>best.score)best={score:s.score,a,b,ws,tw,aims};}return best;}
export function chooseMove(a,units,tiles){let occupied=new Set(units.filter(u=>u!==a&&!u.dead).map(u=>key(u.q,u.r))),targets=units.filter(u=>u.side!==a.side&&!u.dead),o=new MoveOrder(a,tiles,occupied,new Set(units.filter(u=>u!==a&&!u.dead&&u.side===a.side).map(u=>key(u.q,u.r)))),best={score:-Infinity,p:null};if(!targets.length)return o;for(let mode of ['walk','run','jump'])for(let arr of o.ranges[mode].values())for(let p of arr){if(p.cost===0)continue;let temp={...a,...p},d=Math.min(...targets.map(b=>distance(temp,b))),h=tiles.get(key(p.q,p.r));let shoot=chooseFire(temp,targets,tiles).score;let hazards=(mode==='jump'?[h]:p.path.map(x=>tiles.get(key(x.q,x.r)))).map(terrainPSR).filter(Boolean),risk=1-hazards.reduce((v,x)=>v*odds(pilotTN(a,mode==='jump'?0:x.mod)),1);let score=shoot*1.7-d*.75+targetModifier(p.steps,mode==='jump')*.5+(h.terrain==='woods'?1:h.terrain==='heavy'?1.5:0)+h.elevation*.4-moveHeat(mode,p.steps)*.15-risk*4;if(score>best.score)best={score,p};}let h=tiles.get(key(a.q,a.r)),hold=chooseFire({...a,mode:'hold',steps:0},targets,tiles).score*1.7-Math.min(...targets.map(b=>distance(a,b)))*.75+(h.terrain==='woods'?1:h.terrain==='heavy'?1.5:0)+h.elevation*.4;if(best.p&&best.score>hold)o.select(best.p.q,best.p.r,best.p.mode,best.p.face);return o;}
