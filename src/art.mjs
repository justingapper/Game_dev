// Original vector tactical silhouettes, not copied or embedded publisher images.
// The nine playable chassis have distinct shoulder / cockpit / weapon profiles.
export function mechArt(name,body,edge,walking=false){
 const chassis=name.split(' ')[0],plate=(d,fill=body)=>`<path d="${d}" fill="${fill}" stroke="${edge}" stroke-width=".9" stroke-linejoin="round"/>`,rect=(x,y,w,h,fill=body)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx=".9" fill="${fill}" stroke="${edge}" stroke-width=".8"/>`,detail=d=>`<path d="${d}" fill="none" stroke="#c4d6d4" stroke-opacity=".55" stroke-width=".7"/>`,gun=(x,y,w,h)=>rect(x,y,w,h,'#25383d')+detail(`M${x+1} ${y+2}v${h-4}`),pod=(x,y,w,h)=>rect(x,y,w,h)+Array.from({length:3},(_,i)=>`<circle cx="${x+w/2}" cy="${y+2+i*(h-4)/2}" r=".8" fill="#f2cb81"/>`).join('');
 const light=['Locust','Commando'].includes(chassis),heavy=['Awesome','BattleMaster','Thunderbolt'].includes(chassis),bird=['Locust','Catapult'].includes(chassis),size=light?4:heavy?7:5.5;
 const leg=(side)=>`<g class="mech-leg ${walking?'stride-'+(side<0?'left':'right'):''}" transform="translate(${side*size} 3)">${plate(bird?'M-2 -1H2L4 4L2 7H-2L-3 4Z':'M-2.4 -1H2.4L3 5L2.4 8H-2.4L-3 5Z')}${rect(-3,8,6,3,'#293d42')}${detail('M-2 4h4')}</g>`;
 let torso,arms,cockpit=rect(-2.5,-10,5,4,'#e2c67e');
 switch(chassis){
 case 'Locust':torso=plate('M-7 -6L-3 -12H3L7 -6L5 4L0 7L-5 4Z');arms=gun(-11,-6,3.5,10)+gun(7.5,-6,3.5,10);cockpit=plate('M-3 -8H3L2 -4H-2Z','#e2c67e');break;
 case 'Commando':torso=plate('M-6 -7H6L5 4L0 6L-5 4Z');arms=pod(-10,-7,4,10)+gun(7,-6,4,12);break;
 case 'Griffin':torso=plate('M-8 -6L-5 -9H5L8 -6L6 5H-6Z');arms=rect(-12,-4,4,10)+gun(8,-8,4,16)+pod(-8,-13,5,8);break;
 case 'Shadow':torso=plate('M-7 -7H7L8 -2L5 5H-5L-8 -2Z');arms=rect(-12,-6,4,11)+rect(8,-5,4,11)+gun(-7,-16,3,14)+pod(4,-11,4,6);break;
 case 'Wolverine':torso=plate('M-8 -8L-4 -9H4L8 -8L7 4H-7Z');arms=rect(-13,-6,5,11)+gun(8,-6,5,15)+pod(-7,-11,4,7);cockpit=rect(-3,-8,6,4,'#e2c67e');break;
 case 'Catapult':torso=plate('M-8 -2L-5 -10H5L8 -2L5 7H-5Z');arms=name.includes('K2')?gun(-13,-12,5,17)+gun(8,-12,5,17):pod(-14,-13,6,14)+pod(8,-13,6,14);cockpit=plate('M-4 -7H4L3 -3H-3Z','#e2c67e');break;
 case 'Thunderbolt':torso=plate('M-9 -8H9L10 -3L7 5H-7L-10 -3Z');arms=gun(10,-5,4,14)+rect(-14,-4,4,11)+pod(-9,-13,7,9);cockpit=rect(1,-10,5,4,'#e2c67e');break;
 case 'Awesome':torso=plate('M-10 -7L-7 -10H7L10 -7L9 5H-9Z');arms=rect(-15,-7,5,13)+gun(10,-9,5,17)+gun(-8,-10,5,7)+gun(3,-10,5,7);cockpit=rect(-2,-12,4,4,'#e2c67e');break;
 default:torso=plate('M-10 -6L-7 -10H7L10 -6L9 5H-9Z');arms=rect(-15,-6,5,12)+gun(10,-7,5,16)+pod(-8,-12,5,8);cockpit=plate('M-4 -12H4L5 -7H-5Z','#e2c67e');break;
 }
 return leg(-1)+leg(1)+torso+arms+cockpit+detail('M-5 1H5M-3 3H3');
}

// Cosmetic style variants share the same chassis geometry and facing. No official art embedded.
export const visualStyles=[['tactical','Tactical sprites','High contrast armor, colored accents and crisp silhouettes.'],['miniature','Painted miniatures','Weathered metal plates, deep shadows and tabletop bases.'],['hybrid','Hybrid command view','Detailed battlefield figures plus a larger unit portrait.']];
export function styledMech(name,side,walking=false,style='tactical',prefix='map'){
 if(style==='miniature')return miniatureMech(name,side,walking);
 const blue=side==='P',edge=blue?'#90d9e6':'#f2a18c',metal=style==='miniature'?(blue?'#49636b':'#795b4f'):(blue?'#487b89':'#a1604c'),shape=mechArt(name,metal,edge,walking);
 // Translucent highlights and shadow offset add depth without altering the silhouette.
 const rim=style==='miniature'?'#d5bda0':'#e1f3ed',shade=style==='miniature'?'#140e0b':'#07141b';
 const shell=shape.replaceAll(`fill="${metal}"`,`fill="url(#${prefix}-armor-${style}-${blue?'blue':'red'})"`).replaceAll('stroke-width=".9"','stroke-width="1.05"');
 return `<g class="styled-mech" data-style="${style}"><g opacity=".55" transform="translate(1.4 2)" fill="${shade}">${shape.replace(/fill="[^"]*"/g,`fill="${shade}"`).replace(/stroke="[^"]*"/g,'stroke="none"')}</g>${shell}<path d="M-5 -3H5M-4 0H4" stroke="${rim}" stroke-opacity=".48" stroke-width=".55" fill="none"/><path d="M-2 -8H2" stroke="#fff4c4" stroke-width=".8" opacity=".8"/></g>`;
}
export function artDefs(prefix='map'){let s='<defs>';for(const [style] of visualStyles)for(const side of ['blue','red']){const colors=side==='blue'?(style==='miniature'?['#8aaba9','#3c555c','#1e2c31']:['#9cd5dd','#477d91','#203d4a']):(style==='miniature'?['#cda18a','#785449','#362c2b']:['#efb394','#aa624f','#502f2c']);s+=`<linearGradient id="${prefix}-armor-${style}-${side}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${colors[0]}"/><stop offset=".45" stop-color="${colors[1]}"/><stop offset="1" stop-color="${colors[2]}"/></linearGradient>`;}return s+'</defs>';}
export function mechPortrait(name,side,style='hybrid'){return `<svg viewBox="-24 -23 48 48" aria-label="${name} illustration" role="img"><ellipse cx="1" cy="14" rx="17" ry="6" fill="#071317" opacity=".75"/>${miniatureMech(name,side,false)}</svg>`;}

// Original axonometric geometry, not official miniature art. Facing arrow remains authoritative.
export function miniatureMech(name,side,walking=false){
 const c=name.split(' ')[0],light=['Locust','Commando'].includes(c),heavy=['Thunderbolt','Awesome','BattleMaster'].includes(c),bird=['Locust','Catapult'].includes(c);
 const body=side==='P'?['#a9c5c3','#65878d','#3e5963']:['#d5aa91','#a3755e','#674b42'],steel=['#aebbb7','#657670','#364345'],dark=['#879398','#4c5b60','#28373a'];
 const proj=([x,y,z])=>[x+.36*y,8+.44*y-.83*z].map(v=>v.toFixed(2)).join(',');
 const poly=(vs,fill)=>`<polygon points="${vs.map(proj).join(' ')}" fill="${fill}" stroke="#243334" stroke-width=".55" stroke-linejoin="round"/>`;
 const box=(x,y,z,w,d,h,p=body)=>{const a=[x,y,z],b=[x+w,y,z],cc=[x+w,y+d,z],e=[x,y+d,z],A=[x,y,z+h],B=[x+w,y,z+h],C=[x+w,y+d,z+h],E=[x,y+d,z+h];return poly([a,e,E,A],p[2])+poly([e,cc,C,E],p[1])+poly([A,B,C,E],p[0])+poly([b,cc,C,B],p[2]);};
 const line=(a,b,color='#e9d8af',opacity=.6)=>`<path d="M${proj(a)}L${proj(b)}" fill="none" stroke="${color}" stroke-width=".65" stroke-opacity="${opacity}"/>`;
 const sw=light?9:heavy?15:12,hip=light?3.1:heavy?5:4,z=bird?11:12,h=light?8:heavy?10:9,aw=light?3:heavy?4.5:3.7;
 let s='<g class="styled-mech miniature-model" data-style="miniature"><ellipse cx="0" cy="10" rx="15.5" ry="6" fill="#101815" opacity=".65"/>';
 for(const sign of [-1,1]){const x=sign*hip-2.1;s+=`<g class="mech-leg ${walking?'stride-'+(sign<0?'left':'right'):''}">`+box(x,-1,0,4.3,6.3,3,dark)+box(x,-1,3,4,4,5)+box(x+.4,bird?-3:-1,7,3.2,4,6,steel)+line([x+.5,3,5],[x+3.5,3,5])+'</g>';}
 s+=box(-sw/2+1,-3,9,sw-2,6,4,dark)+box(-sw/2,-4,z,sw,8,h);
 const ax=sign=>sign<0?-sw/2-aw:sw/2-.2,shoulder=sign=>box(ax(sign),-3.4,z+h-3,aw+.2,6,4),arm=sign=>shoulder(sign)+box(ax(sign)+.3,-2,z-2,aw-.2,4,6,steel),barrel=(sign,long=8)=>shoulder(sign)+box(ax(sign)-.2,-1,z-1,aw+1,5,6,dark)+box(ax(sign)+.6,3,z,aw-1,long,2.8,steel)+box(ax(sign)+.2,3+long,z-.2,aw,1.3,3.3,dark),pod=sign=>box(ax(sign),-3.5,z+1,aw+1,7,h+2)+[0,1,2].map(j=>line([ax(sign)+.65,3.6,z+3+j*2],[ax(sign)+aw-.2,3.6,z+3+j*2],'#243334',1)).join('');
 switch(c){case 'Locust':s+=barrel(-1,3)+barrel(1,3);break;case 'Commando':s+=arm(-1)+barrel(1,4);break;case 'Griffin':s+=arm(-1)+barrel(1,7)+box(0,-4,z+h,4.8,6,3);break;case 'Shadow':s+=arm(-1)+arm(1)+box(-sw/2-1,-3,z+h,3.4,13,3,steel);break;case 'Wolverine':s+=arm(-1)+barrel(1,6)+box(-sw/2,-4,z+h,4.2,4,2.5);break;case 'Catapult':s+=name.includes('K2')?barrel(-1,8)+barrel(1,8):pod(-1)+pod(1);break;case 'Thunderbolt':s+=arm(-1)+barrel(1,6)+box(-sw/2,-4,z+h,6,6,3.8);break;case 'Awesome':s+=arm(-1)+barrel(1,7)+box(-sw/2,-1,z+h-3,4.8,8,3,dark)+box(sw/2-5,-1,z+h-3,4.8,8,3,dark);break;default:s+=arm(-1)+barrel(1,6)+box(-sw/2,-3,z+h,5,5,3);}
 const hw=bird?6:5,hx=c==='Thunderbolt'?1:-hw/2;s+=box(hx,1.5,z+h-1,hw,4,3.4,steel)+poly([[hx+.4,5.55,z+h+.4],[hx+hw-.4,5.55,z+h+.4],[hx+hw-.4,5.55,z+h+1.8],[hx+.4,5.55,z+h+1.8]],'#83c9bb')+line([-sw/2+1,4.1,z+2],[sw/2-1,4.1,z+2]);return s+'</g>';
}
