/* TJDR controls.js uses the same nearest valid edge/center/gap search.
   Work in screen pixels so snapping is independent of HUD size/orientation. */
(()=>{'use strict';window.TTTDHudMagnet=(r,others,w,h,threshold=14,gap=8)=>{
const xs=[{v:r.left,c:threshold+1,s:false}],ys=[{v:r.top,c:threshold+1,s:false}],add=(a,v,old)=>{const c=Math.abs(v-old);if(c<=threshold)a.push({v,c,s:true});};
[16,(w-r.width)/2,w-r.width-16].forEach(x=>add(xs,x,r.left));[16,(h-r.height)/2,h-r.height-16].forEach(y=>add(ys,y,r.top));
others.forEach(t=>{[t.left,t.right-r.width,(t.left+t.right-r.width)/2,t.right+gap,t.left-r.width-gap].forEach(x=>add(xs,x,r.left));[t.top,t.bottom-r.height,(t.top+t.bottom-r.height)/2,t.bottom+gap,t.top-r.height-gap].forEach(y=>add(ys,y,r.top));});let best=null;
for(const x of xs)for(const y of ys){if(x.v<0||y.v<0||x.v+r.width>w||y.v+r.height>h)continue;if(others.some(t=>x.v<t.right-.1&&x.v+r.width>t.left+.1&&y.v<t.bottom-.1&&y.v+r.height>t.top+.1))continue;const score=x.c+y.c;if(!best||score<best.score)best={x,y,score};}
return best?{dx:best.x.v-r.left,dy:best.y.v-r.top,x:best.x.s,y:best.y.s}:{dx:0,dy:0,x:false,y:false};};})();
