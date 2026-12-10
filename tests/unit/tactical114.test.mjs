import {test} from 'node:test';import assert from 'node:assert/strict';
import {tacticalRangeEntries,MoveOrder,key} from './engine.mjs';
import {makeUnit} from './combat.mjs';
import {catalog,structure} from './catalog.mjs';
import {printedSlots} from './slots.mjs';
test('walk tactical overlay includes every legal run fallback and uses exact click-route priority',()=>{
 const a=makeUnit(4,'P',0,0,0),tiles=new Map();for(let q=-10;q<=10;q++)for(let r=-10;r<=10;r++)tiles.set(key(q,r),{q,r,terrain:'clear',elevation:0});
 const order=new MoveOrder(a,tiles,new Set()),entries=tacticalRangeEntries(order,'walk');assert(entries.size>order.ranges.walk.size);assert.equal(entries.size,new Set([...order.ranges.walk.keys(),...order.ranges.run.keys()]).size);
 for(const [k,options] of entries){const [q,r]=k.split(',').map(Number);assert(order.select(q,r,'walk')||order.select(q,r,'run'));assert.deepEqual(order.preview,options[0]);}assert.equal(tacticalRangeEntries(order,'run'),order.ranges.run);assert.equal(tacticalRangeEntries(order,'jump'),order.ranges.jump);
});
// Independent transcription of Wolverine WVR-6R record sheet, Total Warfare 7th printing (2021), printed p.27 (PDF p.29).
test('WVR-6R official record sheet: armor, structure, tonnage, MP, heat sinks, weapon mounts, ammo, BV and printed critical slots',()=>{
 const row=catalog[8];assert.deepEqual(row.slice(0,8),['Wolverine WVR-6R',55,5,5,12,[8,20,20,20,16,16,16,16],[8,6,6],1101]);assert.deepEqual(structure[55],[3,18,13,13,9,9,13,13]);assert.equal(row[8],'ML:H SRM6:LT AC5:RA');assert.equal(row[9],'SRM6:LT:15 AC5:RA:20');
 const R='Roll Again',A=['Shoulder','Upper Arm Actuator','Lower Arm Actuator','Hand Actuator'],L=['Hip','Upper Leg Actuator','Lower Leg Actuator','Foot Actuator'],E='Fusion Engine',J='Jump Jet';const fill=(a,n=12)=>[...a,...Array(n-a.length).fill(R)];assert.deepEqual(printedSlots[8],[['Life Support','Sensors','Cockpit','Medium Laser','Sensors','Life Support'],fill([E,E,E,'Gyro','Gyro','Gyro','Gyro',E,E,E,J]),fill(['SRM 6','SRM 6','Ammo (SRM 6) 15']),fill(['Heat Sink']),fill(A),fill([...A,'AC/5','AC/5','AC/5','AC/5','Ammo (AC/5) 20']),[...L,J,J],[...L,J,J]]);
});
