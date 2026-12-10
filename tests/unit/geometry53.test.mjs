import {test} from 'node:test';import assert from 'node:assert/strict';
import {Game} from './game.mjs';import {checkpoint,restoreCheckpoint} from './save.mjs';
function reject(raw,edit){let s=JSON.parse(raw);edit(s);assert.throws(()=>restoreCheckpoint(JSON.stringify(s)),/Incompatible or damaged battle save/);}
test('all 544 cells must belong to the exact offset 34 × 16 rectangle',()=>{let raw=checkpoint(new Game());assert.equal(checkpoint(restoreCheckpoint(raw)),raw);for(let edit of [s=>s.tiles[0]=['34,0',{...s.tiles[0][1],q:34,c:34}],s=>s.tiles[0]=['0,16',{...s.tiles[0][1],r:16,c:8}],s=>s.tiles[0][1].c=1,s=>s.tiles[0][1].elevation=.5,s=>s.tiles[0][1].elevation=1e100])reject(raw,edit);});
test('each lance must have all its indexed unit slots',()=>{for(let n of [3,4,5]){let raw=checkpoint(new Game(Array(n).fill(4)));assert.equal(checkpoint(restoreCheckpoint(raw)),raw);if(n<5)reject(raw,s=>{s.units[0].i=4;s.units[0].id='P4'});}});
