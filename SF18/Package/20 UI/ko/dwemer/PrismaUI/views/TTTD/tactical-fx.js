(()=>{
const color='255,130,23',rand=i=>{let x=Math.sin(i*136.89+7)*47281;return x-Math.floor(x)},clamp=x=>Math.max(0,Math.min(1,x));
let c,g,timeout;
const sprite=document.createElement('canvas');sprite.width=sprite.height=32;
const ctx=sprite.getContext('2d'),grad=ctx.createRadialGradient(16,16,0,16,16,16);
grad.addColorStop(0,'#fffde9');grad.addColorStop(.18,'rgb('+color+')');grad.addColorStop(.44,'rgba('+color+',.38)');grad.addColorStop(1,'rgba('+color+',0)');
ctx.fillStyle=grad;ctx.fillRect(0,0,32,32);
function hide(){if(c&&!c.hidden){g.clearRect(0,0,c.width,c.height);c.hidden=true}}
window.TTTDTactics=data=>{
 if(!data.some(e=>e.id===-3)){hide();return}
 if(!c){c=document.createElement('canvas');c.id='tactical-fx';c.style.cssText='position:absolute;inset:0;pointer-events:none';document.body.prepend(c);g=c.getContext('2d')}
 const w=innerWidth,h=innerHeight,s=h/900;
 if(c.width!==w||c.height!==h){c.width=w;c.height=h}
 c.hidden=false;clearTimeout(timeout);timeout=setTimeout(hide,230);
 g.clearRect(0,0,w,h);g.globalCompositeOperation='lighter';
 for(const e of data){
 if(e.id!==-3)continue;
 function dot(x,y,r,a){
 if(e.fp)a*=clamp((Math.hypot((x/w-.5)/.115,(y/h-.5)/.14)-1)*3);
 if(a>.002){g.globalAlpha=clamp(a);g.drawImage(sprite,x-r,y-r,2*r,2*r)}
 }
 const X=e.pos?.[0]*w,Y=e.pos?.[1]*h;
 if(e.recall){
 for(let j=0;j<18;j++){
 const n=137*e.slot+6*j,A=rand(n),B=rand(n+1),D=rand(n+2),side=e.pos?(X<w/2?-1:1):(A<.5?-1:1);
 const tx=e.sink?e.sink[0]*w:w*(.5+side*.22),ty=e.sink?e.sink[1]*h:h*.86;
 const split=e.far||!e.pos,local=split&&(!e.pos||j%2===1);
 const x0=(local?tx+side*.21*w:X)+(A-.5)*60*s,y0=(local?ty-.13*h:Y)+(B-.5)*54*s;
 for(let t=0;t<6;t++){
 const q=clamp((e.age-D*.24-(local?.42:0)-t*.011)/(split?.68:1.15)),p=q**1.55*(split&&!local?.19:1);
 const arc=Math.sin(q*Math.PI);
 dot(x0+(tx-x0)*p+arc*(A-.5)*47*s,y0+(ty-y0)*p-arc*s*((split?28:80)+B*52+Math.min(80,Math.max(0,-e.dz*.18))),s*(6+5*B)*(1-t*.105),arc**.52*(1-t/6)**2);
 }
 }
 }else if(e.pos){
 const dx=e.top?e.top[0]*w-X:0,dy=e.top?e.top[1]*h-Y:-55*s,L=Math.hypot(dx,dy),R=Math.min(135*s,Math.max(13*s,L*.86));
 const ux=L>2?dx/L:0,uy=L>2?dy/L:-1;
 for(let j=0;j<32;j++){
 const n=191*e.slot+j*5,a=rand(n)*6.283,v=rand(n+1),dir=v<.65?1:-1;
 const q=clamp((e.age-rand(n+2)*.32)/1.1),amp=Math.sin(q*Math.PI);
 const across=Math.cos(a)*R*(.55+.46*rand(n+3)+q*.08);
 for(let t=0;t<7;t++){
 const z=R*(.14*Math.sin(a)+dir*((1-(1-q)**2)*(.8+rand(n+4))-.056*t));
 dot(X-uy*across+ux*z,Y+ux*across+uy*z,s*(3+rand(n+t)*5),amp*(1-t/8)*(.55+.45*v));
 }
 }
 }
 }
};
})();
