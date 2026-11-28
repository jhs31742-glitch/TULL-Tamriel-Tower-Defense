(()=>{'use strict';
const $=id=>document.getElementById(id),wheel=$('wheel'),buttons=[...document.querySelectorAll('[data-kind]')];
let state=null,layout={x:5000,y:5000,scale:100,shade:true},drag=null,zArmed=false,committed=false;
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
// Same countdown/clockwise mask model as the user's TJDR recovery HUD (cooldown.js).
function cooldownModel(remaining,total=60){
 const left=Number.isFinite(remaining)?Math.max(0,remaining):0,ratio=clamp(left/total,0,1),progress=1-ratio,angle=progress*Math.PI*2-Math.PI/2;
 const x=50+50*Math.cos(angle),y=50+50*Math.sin(angle);
 return {left,full:ratio===1,hidden:left<=0,path:ratio>0&&ratio<1?`M50 50 L${x.toFixed(4)} ${y.toFixed(4)} A50 50 0 ${ratio>.5?1:0} 1 50 0 Z`:'',text:left>=10?String(Math.ceil(left)):String(Math.max(.1,Math.ceil(left*10)/10).toFixed(1))};
}
function send(token){if(typeof window.tttdWheelCommand==='function')window.tttdWheelCommand(token);}
function fit(){
 const w=window.innerWidth,h=window.innerHeight;
 // Keep the full diamond plus its hint within the viewport, even at large UI scale.
 const scale=Math.min(layout.scale/100,(w-28)/500,(h-52)/540);
 const half=252*scale,below=(state?.editor?252:280)*scale;
 const x=clamp(layout.x/10000*w,half+14,w-half-14),y=clamp(layout.y/10000*h,half+14,h-below-14);
 wheel.style.left=x+'px';wheel.style.top=y+'px';wheel.style.setProperty('--scale',scale);
 layout.x=Math.round(x/w*10000);layout.y=Math.round(y/h*10000);
 $('shade').hidden=layout.shade===false;$('shade-toggle').checked=layout.shade!==false;
 $('scale').value=layout.scale;$('scale-value').textContent=layout.scale+'%';
}
function choose(kind){if(!state||state.editor||committed)return;if(kind==='z'){if(!zArmed||state.cooldown>0||state.maintenance===false)return;}else if(!(state.unlocked&(1<<Number(kind))))return;committed=true;send(kind);}
window.TTTDWheelUpdate=payload=>{
 let s;try{s=typeof payload==='string'?JSON.parse(payload):payload;}catch{return;}if(!s||!Number.isFinite(s.x)||!Number.isFinite(s.y)||!Number.isFinite(s.scale))return;
 state=s;layout={x:clamp(s.x,0,10000),y:clamp(s.y,0,10000),scale:clamp(s.scale,40,180),shade:s.shade!==false};zArmed=!!s.armed;committed=false;drag=null;
 document.body.classList.toggle('editing',!!s.editor);$('editor').hidden=!s.editor;
 const names=s.language?['Rapid','Flame','Long range','Mortar']:['연사형','방사형','장거리형','박격포형'];
 buttons.forEach(b=>{const k=b.dataset.kind;if(k==='z'){b.disabled=!s.editor&&(s.cooldown>0||s.maintenance===false);b.querySelector('b').textContent=s.language?'Fleet maintenance':'전체 포탑 정비';return;}const i=Number(k);b.disabled=!s.editor&&!(s.unlocked&(1<<i));b.classList.toggle('selected',i===s.selected);b.querySelector('b').textContent=names[i];b.title=(s.unlocked&(1<<i))?'':(s.language?'Blueprint locked':'미해금 설계');});
 document.querySelector('.center').classList.toggle('cooling',s.cooldown>0);
 const cd=cooldownModel(s.cooldown);if(cd.hidden)$('cooldown-mask').setAttribute('hidden','');else $('cooldown-mask').removeAttribute('hidden');$('cooldown-full').style.display=cd.full?'block':'none';$('cooldown-sector').style.display=cd.full?'none':'block';$('cooldown-sector').setAttribute('d',cd.path);
 $('cooldown').textContent=cd.hidden?(s.maintenance===false?(s.language?'Claim wrench':'스패너 수령 필요'):(s.language?'Ready':'사용 가능')):cd.text;
 $('hint').textContent=s.language?'W / A / S / D · Select   Z · Maintain all   ESC · Cancel':'W / A / S / D · 포탑 선택　 Z · 전체 정비　 ESC · 취소';
 fit();document.body.style.visibility='visible';
};
buttons.forEach(b=>b.addEventListener('click',()=>{if(b.dataset.kind==='z')zArmed=true;choose(b.dataset.kind);}));
window.addEventListener('keyup',e=>{if((e.code||e.key)==='KeyZ'||e.keyCode===90||e.key?.toLowerCase()==='z')zArmed=true;});
window.addEventListener('keydown',e=>{e.preventDefault();e.stopPropagation();if(e.repeat)return;const code=e.code||(e.keyCode===27?'Escape':e.keyCode?'Key'+String.fromCharCode(e.keyCode):e.key==='Escape'?'Escape':'Key'+(e.key||'').toUpperCase());if(code==='Escape'){send('close');return;}if(state?.editor)return;const key={KeyW:'0',KeyS:'1',KeyA:'2',KeyD:'3',KeyZ:'z'}[code];if(key)choose(key);},true);
wheel.addEventListener('pointerdown',e=>{if(!state?.editor||e.button!==0)return;e.preventDefault();wheel.setPointerCapture(e.pointerId);drag={id:e.pointerId,x:e.clientX,y:e.clientY,lx:layout.x,ly:layout.y};});
wheel.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;layout.x=drag.lx+(e.clientX-drag.x)/window.innerWidth*10000;layout.y=drag.ly+(e.clientY-drag.y)/window.innerHeight*10000;fit();});
wheel.addEventListener('pointerup',()=>drag=null);wheel.addEventListener('pointercancel',()=>drag=null);
wheel.addEventListener('wheel',e=>{if(!state?.editor)return;e.preventDefault();layout.scale=clamp(layout.scale+(e.deltaY<0?5:-5),40,180);fit();},{passive:false});
 // Native commands are committed only by Save. Escape/Cancel preserve the previous INI.
$('shade-toggle').addEventListener('change',e=>{layout.shade=e.target.checked;fit();});
$('scale').addEventListener('input',e=>{layout.scale=Number(e.target.value);fit();});
$('reset').addEventListener('click',()=>{layout={x:5000,y:5000,scale:100,shade:true};fit();});
$('save').addEventListener('click',()=>send(`save:${Math.round(layout.x)}:${Math.round(layout.y)}:${layout.scale}:${layout.shade?1:0}`));
$('cancel').addEventListener('click',()=>send('close'));
window.addEventListener('resize',fit);window.addEventListener('contextmenu',e=>e.preventDefault());
})();




