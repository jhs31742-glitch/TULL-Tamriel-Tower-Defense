(function(root){'use strict';
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),mul=(a,s)=>a.map(x=>x*s);
function frame(camera){const p=camera.pitch*Math.PI/180;return {origin:[0,0,camera.height],right:[1,0,0],forward:[0,Math.cos(p),Math.sin(p)],up:[0,-Math.sin(p),Math.cos(p)]};}
function toCamera(position,camera){const f=frame(camera),v=position.map((x,i)=>x-f.origin[i]);return [dot(v,f.right),dot(v,f.forward),dot(v,f.up)];}
function toFeet(position,camera){const f=frame(camera);return add(f.origin,add(mul(f.right,position[0]),add(mul(f.forward,position[1]),mul(f.up,position[2]))));}
function focal(camera,width){return width/(2*Math.tan(camera.fov*Math.PI/360));}
function project(position,camera,width,height){const v=toCamera(position,camera);if(v[1]<=1)return null;const f=focal(camera,width);return [width/2+f*v[0]/v[1],height/2-f*v[2]/v[1]];}
function drag(position,dx,dy,camera,width){const v=toCamera(position,camera),factor=Math.max(1,v[1])/focal(camera,width);return toFeet([v[0]+dx*factor,v[1],v[2]-dy*factor],camera);}
function corner(view,x,z){return view.position.map((p,i)=>p+view.scale*(view.basis[0][i]*x+view.basis[2][i]*z));}
const api={frame,toCamera,toFeet,focal,project,drag,corner};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TTTDFirstPersonMath=api;
})(globalThis);
