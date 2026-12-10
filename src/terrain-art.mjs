// Original procedural terrain. Art is a deterministic view of the authoritative hex map;
// it does not change terrain classifications, elevation, movement or random dice.
export const terrainBiomes={
 valley:{label:'Temperate river valley',ground:['#778950','#9da56b','#53683f'],wood:['#385a32','#66864b','#253c27'],water:['#376d78','#508e95','#244c61'],rock:['#8e8d79','#c0b8a0','#56594e']},
 woodland:{label:'Lush woodland',ground:['#597b43','#819652','#405a33'],wood:['#284d31','#51844c','#193b2b'],water:['#316d65','#549b89','#224b51'],rock:['#777d64','#adb397','#424b40']},
 alpine:{label:'Alpine highlands',ground:['#828b73','#b2b5a0','#59695d'],wood:['#385e51','#76948a','#263e39'],water:['#417e96','#79b5c1','#31566f'],rock:['#8b9391','#d1d1c7','#555f60']},
 badlands:{label:'Arid badlands',ground:['#b39466','#d2b17c','#96764f'],wood:['#78733f','#a5a16a','#514e32'],water:['#467b7b','#79b6ac','#31585c'],rock:['#a47a58','#d5ad82','#735342']},
 snow:{label:'Snow and tundra',ground:['#b7c4c3','#e1e8e5','#8a9da0'],wood:['#536e63','#8caaa0','#314b47'],water:['#477d9a','#9bced4','#365b7a'],rock:['#8e9b9e','#d7dfe0','#5b6b72']},
 ash:{label:'Volcanic ash wastes',ground:['#65615d','#8a8275','#484741'],wood:['#525d44','#7d835c','#333b2c'],water:['#50696e','#83a5a6','#364e56'],rock:['#69605d','#a79a8f','#403a39']},
 scenic:{label:'Scenic miniature battlefield',ground:['#859a54','#adba70','#586e37'],wood:['#3f6b35','#7ca24f','#29482b'],water:['#387c87','#78b7b4','#24505a'],rock:['#99917a','#d0c5aa','#5b5b50']}
};
export const terrainViews={oblique:'Slanted tactical',overhead:'Overhead'};
export function terrainProjection(view='oblique'){return view==='overhead'?{scale:1,offset:0}:{scale:.82,offset:48};}
export function terrainXY(q,r,view='oblique'){const {scale,offset}=terrainProjection(view);return [32+Math.sqrt(3)*20*(q+r/2),offset+scale*(32+30*r)];}
export function terrainPoints(x,y,r=20,view='oblique'){const {scale}=terrainProjection(view);return Array.from({length:6},(_,i)=>{const a=(60*i-90)*Math.PI/180;return [x+r*Math.cos(a),y+r*Math.sin(a)*scale];});}
export function terrainSignature(tiles,biome,view){return JSON.stringify([biome,view,[...tiles.values()].map(h=>[h.q,h.r,h.terrain,h.elevation,!!h.bridge,h.depth??null])]);}
// Hash integer coordinates rather than using the game's dice stream.
function terrainHash(a,b,c=0){let n=Math.imul(a|0,374761393)^Math.imul(b|0,668265263)^Math.imul(c|0,1274126177);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967296;}
export function terrainEdge(a,b){ // symmetric midpoint wobble; identical shared border in either direction
 const x=(a[0]+b[0])/2,y=(a[1]+b[1])/2,ix=Math.round(x*100),iy=Math.round(y*100);
 return [x+(terrainHash(ix,iy,1)-.5)*12,y+(terrainHash(ix,iy,2)-.5)*12];
}
// Cosmetic relief: interpolate authoritative levels in unprojected map space.
export function terrainRelief(tiles,width=1300,height=575,step=3){
 const cols=Math.ceil(width/step)+1,rows=Math.ceil(height/step)+1,n=cols*rows;
 const z=new Float32Array(n),wet=new Float32Array(n),weight=new Float32Array(n),reach=72;
 for(const h of tiles.values()){
  const [x,y]=terrainXY(h.q,h.r,'overhead'),water=h.terrain==='water',e=water?-(h.depth??Math.max(1,-h.elevation)):h.elevation;
  for(let j=Math.max(0,Math.ceil((y-reach)/step));j<=Math.min(rows-1,Math.floor((y+reach)/step));j++)for(let i=Math.max(0,Math.ceil((x-reach)/step));i<=Math.min(cols-1,Math.floor((x+reach)/step));i++){
   const d2=(i*step-x)**2+(j*step-y)**2;if(d2>=reach*reach)continue;
   const w=Math.exp(-d2/1152)*(1-d2/(reach*reach))**2,k=j*cols+i;
   z[k]+=w*e;wet[k]+=w*Number(water);weight[k]+=w;
  }
 }
 for(let k=0;k<n;k++)if(weight[k]){z[k]/=weight[k];wet[k]/=weight[k];}
 return {z,wet,weight,cols,rows,step};
}
function terrainNoise(x,y,period,seed){const a=x/period,b=y/period,i=Math.floor(a),j=Math.floor(b),u=a-i,v=b-j,s=u*u*(3-2*u),t=v*v*(3-2*v);return (1-t)*((1-s)*terrainHash(i,j,seed)+s*terrainHash(i+1,j,seed))+t*((1-s)*terrainHash(i,j+1,seed)+s*terrainHash(i+1,j+1,seed));}
export function terrainSurface(field){
 const {z,wet,weight,cols,rows,step}=field,out=new Uint8ClampedArray(cols*rows*4);
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
  const k=j*cols+i;if(!weight[k])continue;const x=i*step,y=j*step;
  const dx=(z[j*cols+Math.min(cols-1,i+1)]-z[j*cols+Math.max(0,i-1)])/(2*step),dy=(z[Math.min(rows-1,j+1)*cols+i]-z[Math.max(0,j-1)*cols+i])/(2*step);
  const broad=terrainNoise(x,y,85,11)-.5,mid=terrainNoise(x,y,23,17)-.5,fine=terrainNoise(x,y,5,19)-.5;
  const hill=Math.max(-.55,Math.min(.40,(dx+dy)*14)),shore=wet[k];
  const shade=(hill+.16*broad+.13*mid+.09*fine)*(1-.7*shore)-.05*shore;
  const pos=k*4,light=shade>=0;out[pos]=light?245:25;out[pos+1]=light?231:32;out[pos+2]=light?191:26;out[pos+3]=Math.min(145,Math.round(Math.abs(shade)*255));
 }
 return out;
}
function paintRelief(ctx,tiles,cells,view,width,height){
 const field=terrainRelief(tiles,width,height),raster=terrainSurface(field),{cols,rows,step}=field;
 const layer=ctx.canvas.ownerDocument.createElement('canvas');layer.width=cols;layer.height=rows;const lc=layer.getContext('2d'),image=lc.createImageData(cols,rows);image.data.set(raster);lc.putImageData(image,0,0);
 const {scale,offset}=terrainProjection(view);ctx.save();ctx.beginPath();
 for(const h of cells){const p=terrainPoints(...terrainXY(h.q,h.r,view),20,view);ctx.moveTo(...p[0]);for(let i=1;i<=p.length;i++)ctx.quadraticCurveTo(...terrainEdge(p[i-1],p[i%p.length]),...p[i%p.length]);ctx.closePath();}
 ctx.clip();ctx.imageSmoothingEnabled=true;ctx.drawImage(layer,0,offset,cols*step,rows*step*scale);ctx.restore();
}
function shape(ctx,points,organic=false){ctx.beginPath();ctx.moveTo(...points[0]);for(let i=1;i<=points.length;i++){const a=points[i-1],b=points[i%points.length];if(organic)ctx.quadraticCurveTo(...terrainEdge(a,b),...b);else ctx.lineTo(...b);}ctx.closePath();}
function terrainPalette(h,p){return h.terrain==='water'?p.water:['woods','heavy'].includes(h.terrain)?p.wood:['rough','rubble'].includes(h.terrain)?p.rock:p.ground;}
function ellipse(ctx,x,y,rx,ry,fill){ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();}
// Draw once per board/palette/view change. The background sits behind the exact SVG hex hit targets.
export function paintTerrain(ctx,tiles,biome='valley',view='oblique',width=1300,height=575){
 const p=terrainBiomes[biome]||terrainBiomes.valley,{scale}=terrainProjection(view),cells=[...tiles.values()],centers=new Map(cells.map(h=>[terrainXY(h.q,h.r,view).map(v=>Math.round(v*100)).join(','),h]));
 ctx.fillStyle='#26332e';ctx.fillRect(0,0,width,height);
 // First paint all organic ground regions. Shared edges eliminate tile seams.
 for(const h of cells){const [x,y]=terrainXY(h.q,h.r,view),vertices=terrainPoints(x,y,20,view),pal=terrainPalette(h,p);
  const grad=ctx.createLinearGradient(0,0,width,height);grad.addColorStop(0,pal[0]);grad.addColorStop(.25,pal[1]);grad.addColorStop(.5,pal[0]);grad.addColorStop(.77,pal[1]);grad.addColorStop(1,pal[0]);
  shape(ctx,vertices,true);ctx.fillStyle=grad;ctx.fill();ctx.strokeStyle=grad;ctx.lineWidth=.65;ctx.stroke();
 }
 paintRelief(ctx,tiles,cells,view,width,height);
 // Surface detail and light/shadow. A stable seed makes repainting a pure visual operation.
 for(const h of cells){const [x,y]=terrainXY(h.q,h.r,view),vertices=terrainPoints(x,y,20,view),pal=terrainPalette(h,p),rand=i=>terrainHash(h.q,h.r,i+13);
  ctx.save();shape(ctx,vertices,true);ctx.clip();
  if(h.terrain==='water'){
   // Trace only actual shorelines, not shared water-to-water borders.
   for(let i=0;i<6;i++){const a=vertices[i],b=vertices[(i+1)%6],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;const n=centers.get([2*mx-x,2*my-y].map(v=>Math.round(v*100)).join(','));if(n?.terrain==='water')continue;ctx.beginPath();ctx.moveTo(...a);ctx.quadraticCurveTo(...terrainEdge(a,b),...b);ctx.strokeStyle='rgba(141,178,151,.32)';ctx.lineWidth=8;ctx.stroke();ctx.strokeStyle='rgba(196,210,166,.55)';ctx.lineWidth=3.2;ctx.stroke();ctx.strokeStyle='rgba(33,65,58,.35)';ctx.lineWidth=.8;ctx.stroke();}
   for(let i=0;i<7;i++){const xx=x-20+rand(i*3)*40,yy=y-18*scale+rand(i*3+1)*36*scale;ctx.beginPath();ctx.moveTo(xx,yy);ctx.quadraticCurveTo(xx+4,yy-2,xx+8+rand(i*3+2)*9,yy);ctx.strokeStyle=i%3===0?'rgba(219,249,235,.28)':'rgba(19,62,79,.20)';ctx.lineWidth=.65;ctx.stroke();}
  }else{
   ctx.globalAlpha=.28;for(let i=0;i<36;i++){const xx=x+(rand(i*4)-.5)*42,yy=y+(rand(i*4+1)-.5)*40*scale;ellipse(ctx,xx,yy,.35+rand(i*4+2)*1.7,.35+rand(i*4+3)*.65,i%3===0?pal[1]:pal[2]);}ctx.globalAlpha=1;
   if(['rough','rubble'].includes(h.terrain)||h.elevation>1){const count=h.terrain==='rubble'?8:5;for(let i=0;i<count;i++){const xx=x+(rand(130+i*3)-.5)*32,yy=y+(rand(131+i*3)-.5)*28*scale,s=1.5+rand(132+i*3)*3.5;ellipse(ctx,xx+1,yy+1.8,s*1.3,s*.7,'#353b30');ctx.beginPath();ctx.moveTo(xx-s,yy);ctx.lineTo(xx-s*.4,yy-s);ctx.lineTo(xx+s*.7,yy-s*.65);ctx.lineTo(xx+s,yy+.8);ctx.closePath();ctx.fillStyle=p.rock[0];ctx.fill();ctx.strokeStyle=p.rock[1];ctx.lineWidth=.5;ctx.stroke();}}
  }
  ctx.restore();
 }
 // Tree canopies are clustered across wooded regions and cast a small, consistent shadow.
 for(const h of cells){if(!['woods','heavy'].includes(h.terrain))continue;const [x,y]=terrainXY(h.q,h.r,view),count=h.terrain==='heavy'?12:7,rand=i=>terrainHash(h.q,h.r,i+701),trees=[];
  for(let i=0;i<count;i++){let a=rand(i*4)*Math.PI*2,r=4+rand(i*4+1)*11;trees.push([x+Math.cos(a)*r,y+Math.sin(a)*r*scale,2.6+rand(i*4+2)*2.5,rand(i*4+3)]);}trees.sort((a,b)=>a[1]-b[1]);
  for(const [xx,yy,s,t] of trees){ellipse(ctx,xx+s*.65,yy+s*.75,s*1.55,s*.82,'rgba(16,24,17,.26)');ellipse(ctx,xx+2.2,yy+2.5,s*1.10,s*.63,'rgba(19,29,21,.30)');ctx.fillStyle=p.rock[2];ctx.fillRect(xx-.55,yy-2,1.1,3.8);ellipse(ctx,xx,yy-2,s,s*.94,p.wood[2]);ellipse(ctx,xx-.7,yy-3,s*.81,s*.72,p.wood[0]);ellipse(ctx,xx-1,yy-4,s*.48,s*.43,p.wood[1]);for(let j=0;j<5;j++){const a=t*6.28+j*2.4;ellipse(ctx,xx+Math.cos(a)*s*.42,yy-3+Math.sin(a)*s*.39,s*.28,s*.23,j%2?p.wood[0]:p.wood[1]);}if(biome==='alpine'||biome==='snow'){for(let j=0;j<3;j++){ctx.beginPath();ctx.moveTo(xx,yy-s*(2.0-j*.4));ctx.lineTo(xx-s*(.45+j*.25),yy-s*(.3-j*.18));ctx.lineTo(xx+s*(.45+j*.25),yy-s*(.3-j*.18));ctx.closePath();ctx.fillStyle=j===0?p.wood[1]:j===1?p.wood[0]:p.wood[2];ctx.fill();}if(biome==='snow')ellipse(ctx,xx-.6,yy-s*1.4,s*.32,s*.18,'#e1e8e5');}}
 }
 for(const h of cells){if(!h.bridge)continue;const [x,y]=terrainXY(h.q,h.r,view);ctx.fillStyle='#4c4335';ctx.fillRect(x-16,y-5,32,10);ctx.fillStyle='#b9a17a';ctx.fillRect(x-15,y-3.5,30,7);ctx.strokeStyle='#6e5b43';ctx.lineWidth=.7;for(let i=-12;i<15;i+=4){ctx.beginPath();ctx.moveTo(x+i,y-3.5);ctx.lineTo(x+i,y+3.5);ctx.stroke();}}
}
