// Independently checked against rendered official A Game of Armored Combat sheets,
// PDF pages 2–5, 2018 copyright. Source: https://battletech.com/wp-content/uploads/sites/6/2025/07/RS%20AGoAC%20Epub%201-26-19a.pdf
import {test} from 'node:test';import assert from 'node:assert/strict';
import {catalog,structure} from './catalog.mjs';import {printedSlots} from './slots.mjs';import {makeUnit} from './combat.mjs';
const R='Roll Again',E='Fusion Engine',H='Heat Sink',A=['Shoulder','Upper Arm Actuator'],B=[...A,'Lower Arm Actuator','Hand Actuator'],L=['Hip','Upper Leg Actuator','Lower Leg Actuator','Foot Actuator'];
const fill=(a=[],n=12)=>[...a,...Array(n-a.length).fill(R)];
const head=['Life Support','Sensors','Cockpit',R,'Sensors','Life Support'];
const center=[E,E,E,'Gyro','Gyro','Gyro','Gyro',E,E,E];
const rows=[
 {index:0,data:['Locust LCT-1E',20,8,0,10,[8,10,8,8,4,4,8,8],[2,2,2],553,'ML:RA SL:RA ML:LA SL:LA','',2],run:12,internal:[3,6,5,5,3,3,4,4],slots:[head,fill(center),fill(),fill(),fill([...A,'Medium Laser','Small Laser']),fill([...A,'Medium Laser','Small Laser']),[...L,H,H],[...L,H,H]]},
 {index:1,data:['Locust LCT-1V',20,8,0,10,[8,10,8,8,4,4,8,8],[2,2,2],432,'ML:CT MG:RA MG:LA','MG:CT:200',3],run:12,internal:[3,6,5,5,3,3,4,4],slots:[head,[...center,'Medium Laser','Ammo (Machine Gun) 200'],fill(),fill(),fill([...A,'Machine Gun']),fill([...A,'Machine Gun']),[...L,H,H],[...L,H,H]]},
 {index:2,data:['Commando COM-2D',25,6,0,10,[6,8,6,6,6,6,8,8],[4,3,3],541,'SRM6:CT SRM4:RA ML:LA','SRM6:LT:15 SRM4:RT:25',4],run:9,internal:[3,8,6,6,4,4,6,6],slots:[head,[...center,'SRM 6','SRM 6'],fill([H,H,'Ammo (SRM 6) 15']),fill([H,H,'Ammo (SRM 4) 25']),fill([...B,'Medium Laser']),fill([...B,'SRM 4']),fill(L,6),fill(L,6)]},
 {index:3,data:['Commando COM-3A',25,6,0,10,[4,6,4,4,4,4,6,6],[4,3,3],540,'SRM6:CT FL:RA SRM6:RA ML:LA','SRM6:RT:15',5],run:9,internal:[3,8,6,6,4,4,6,6],slots:[head,[...center,'SRM 6','SRM 6'],fill(),fill(['Ammo (SRM 6) 15']),fill([...B,'Medium Laser']),fill([...B,'SRM 6','SRM 6','Flamer']),[...L,H,H],[...L,H,H]]}
];
for(const f of rows)test(`${f.data[0]} official rendered record sheet: complete inventory, armor, structure and 78 slots`,()=>{
 assert.deepEqual(catalog[f.index],f.data);assert.deepEqual(structure[f.data[1]],f.internal);assert.deepEqual(printedSlots[f.index],f.slots);assert.equal(f.slots.flat().length,78);assert.equal(Math.ceil(f.data[2]*1.5),f.run);
});
