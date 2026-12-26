window.TTTDInstalledLanguage='en';
(()=>{const lang=window.TTTDInstalledLanguage||'ko';document.documentElement.lang=lang;window.TTTDUILocale={get:()=>lang,resolve:()=>lang,set:()=>lang};})();
;
/* Each view owns its stream gate. Old-save or out-of-order packets cannot repaint it. */
(()=>{'use strict';window.TTTDProtocol={gate(){let epoch=-1,sequence=-1;return packet=>{if(packet?.epoch===undefined&&packet?.sequence===undefined)return true;const e=packet?.epoch,s=packet?.sequence;if(!Number.isSafeInteger(e)||!Number.isSafeInteger(s)||e<0||s<0||e<epoch||e===epoch&&s<=sequence)return false;epoch=e;sequence=s;return true;};}};})();

;


;


;
/* TJDR controls.js uses the same nearest valid edge/center/gap search.
   Work in screen pixels so snapping is independent of HUD size/orientation. */
(()=>{'use strict';window.TTTDHudMagnet=(r,others,w,h,threshold=14,gap=8)=>{
const xs=[{v:r.left,c:threshold+1,s:false}],ys=[{v:r.top,c:threshold+1,s:false}],add=(a,v,old)=>{const c=Math.abs(v-old);if(c<=threshold)a.push({v,c,s:true});};
[16,(w-r.width)/2,w-r.width-16].forEach(x=>add(xs,x,r.left));[16,(h-r.height)/2,h-r.height-16].forEach(y=>add(ys,y,r.top));
others.forEach(t=>{[t.left,t.right-r.width,(t.left+t.right-r.width)/2,t.right+gap,t.left-r.width-gap].forEach(x=>add(xs,x,r.left));[t.top,t.bottom-r.height,(t.top+t.bottom-r.height)/2,t.bottom+gap,t.top-r.height-gap].forEach(y=>add(ys,y,r.top));});let best=null;
for(const x of xs)for(const y of ys){if(x.v<0||y.v<0||x.v+r.width>w||y.v+r.height>h)continue;if(others.some(t=>x.v<t.right-.1&&x.v+r.width>t.left+.1&&y.v<t.bottom-.1&&y.v+r.height>t.top+.1))continue;const score=x.c+y.c;if(!best||score<best.score)best={x,y,score};}
return best?{dx:best.x.v-r.left,dy:best.y.v-r.top,x:best.x.s,y:best.y.s}:{dx:0,dy:0,x:false,y:false};};})();

;
(()=>{'use strict';
const $=id=>document.getElementById(id),wheel=$('wheel'),buttons=[...document.querySelectorAll('[data-kind]')],gate=TTTDProtocol.gate(),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
let state=null,layout={x:8000,y:5000,scale:100,shade:false},hudLayout={x:5000,y:9100,scale:100,opacity:100,style:1,show:true,vertical:false},abilityLayout={x:5000,y:8300,scale:100,enabled:true,vertical:false,opacity:100},target='wheel',drag=null,armed=false,committed=false,charge={},abilities={};
const fixedStyle=1;let magnetEnabled=true;try{magnetEnabled=localStorage.getItem('tttd-hud-magnet')!=='0'}catch{}
const active=()=>target==='hud'?hudLayout:target==='ability'?abilityLayout:layout;
function send(s){if(typeof window.tttdWheelCommand==='function')window.tttdWheelCommand(s);}
function segments(id,value){document.querySelectorAll('#'+id+' button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.value===String(value))));}
function fit(){const w=innerWidth,h=innerHeight,scale=Math.min(layout.scale/100,(w-28)/510,(h-32)/625),half=248*scale,above=260*scale,below=(state?.ex&&!state.editor?344:270)*scale,x=clamp(w*layout.x/10000,half+12,w-half-12),y=clamp(h*layout.y/10000,above+12,h-below-12);wheel.style.left=x+'px';wheel.style.top=y+'px';wheel.style.setProperty('--scale',scale);layout.x=Math.round(x/w*10000);layout.y=Math.round(y/h*10000);

 $('shade').hidden=!layout.shade;$('shade-toggle').checked=layout.shade;$('magnet').checked=magnetEnabled;hudLayout.style=fixedStyle;
 segments('edit-target',target);segments('hud-direction',+!!hudLayout.vertical);segments('ability-direction',+!!abilityLayout.vertical);segments('hud-visible',+hudLayout.show);segments('ability-visible',+abilityLayout.enabled);segments('magnet-switch',+magnetEnabled);
 $('hud-options').hidden=target!=='hud';$('ability-options').hidden=target!=='ability';$('opacity-row').hidden=target==='wheel';document.querySelector('.target-options').hidden=target==='wheel';
 $('scale').min=target==='wheel'?40:50;$('scale').max=target==='wheel'?180:200;$('scale').value=active().scale;$('scale-value').textContent=active().scale+'%';$('hud-opacity').value=active().opacity||100;$('opacity-value').textContent=(active().opacity||100)+'%';$('hud-show').checked=hudLayout.show;$('ability-show').checked=abilityLayout.enabled;
 if(!state?.editor){TTTDChargeHUD.update({show:false});TTTDAbilityHUD.update({show:false,editor:false});}
 if(state?.editor){TTTDChargeHUD.update({...charge,show:true,editor:true,layout:hudLayout});TTTDAbilityHUD.update({...abilities,show:true,editor:true,layout:abilityLayout});Object.assign(hudLayout,TTTDChargeHUD.getLayout());Object.assign(abilityLayout,TTTDAbilityHUD.getLayout());}
}

function timers(){const r=abilities.remaining||[0,0,0,0],total=abilities.total||[20,5,60,0];for(const [skill,i]of [['q',0],['r',1],['z',2],['f',3]]){const b=document.querySelector(`[data-kind="${skill}"]`);if(!b)continue;const left=Math.max(0,Number(r[i])||0),ratio=clamp(left/Math.max(1,total[i]),0,1);b.disabled=!state?.editor&&(left>0||(skill==='z'?state?.maintenance===false:!state?.fleet));b.classList.toggle('cooling',left>0);b.querySelector('small').textContent=left>0?(left>=10?Math.ceil(left):left.toFixed(1)):(state?.language?{q:'Recall',r:'Redeploy',z:'Maintain',f:'Detonate'}[skill]:{q:"Recall",r:"Redeploy",z:"Maintenance",f:"Detonate"}[skill]);let svg=b.querySelector('.action-cd');if(!svg){svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 100 100');svg.classList.add('action-cd');svg.innerHTML='<circle cx="50" cy="50" r="46"/>';b.append(svg);}svg.style.visibility=left>0?'visible':'hidden';svg.firstElementChild.setAttribute('stroke-dasharray',`${(ratio*289.027).toFixed(2)} 289.027`);}}
const exCall=$('exCall');
const shipKey=exCall.querySelector('em');
function showEX(s){
 const sec=Math.max(0,Math.ceil(Number(s.exSeconds)||0));
 const time=String(sec)+'s';
 const caption=sec?time:'SPACE';
 if(shipKey.textContent!==caption){
  shipKey.textContent=caption;
  shipKey.style.fontVariantNumeric='tabular-nums';
  shipKey.style.fontSize=sec?'19px':'';
  exCall.style.filter=sec?'none':'';
  exCall.querySelector('img').style.filter=sec?'brightness(.47) saturate(.45)':'';
 }

 exCall.hidden=!s.ex||!!s.editor;
 exCall.disabled=exCall.hidden||sec>0||s.exCooling||(!s.exActive&&(s.exIndoor||s.exAbsent));
 exCall.ariaLabel=sec?((s.language?'Cooldown ':'재사용 대기 ')+time):s.exActive?'Recall':s.exAbsent?'Missing ship':s.exIndoor?'Outdoors only':'Summon ship';
}
function activateEX(){if(state?.ex&&!state.editor&&!exCall.disabled&&!committed){committed=true;send('ex')}}
exCall.onclick=activateEX;
function choose(k){if(!state||state.editor||committed)return;if(['q','r','z','f'].includes(k)){const i={q:0,r:1,z:2,f:3}[k];if((Number(abilities.remaining?.[i])||0)>0||k==='z'&&(!armed||state.maintenance===false)||k!=='z'&&!state.fleet)return;}else if(!(state.unlocked&(1<<Number(k))))return;committed=true;send(k);}
window.TTTDWheelUpdate=payload=>{let s;try{s=typeof payload==='string'?JSON.parse(payload):payload;}catch{return;}if(!s||!gate(s))return;s.language=window.TTTDInstalledLanguage==='en';state=s;committed=false;showEX(s);armed=!!s.armed;layout={x:s.x,y:s.y,scale:s.scale,shade:s.shade===true};charge=s.charge||{};abilities=charge.abilities||{remaining:[0,0,s.cooldown,0],total:[20,5,60,0]};hudLayout={...hudLayout,...charge.layout,style:fixedStyle};abilityLayout={...abilityLayout,...abilities.layout};document.body.classList.toggle('editing',!!s.editor);$('editor').hidden=!s.editor;guideX.hidden=guideY.hidden=true;target='wheel';
 const names=s.language?['Rapid','Flame','Long range','Mortar']:["Rapid","Flame","Long range","Mortar"];buttons.forEach(b=>{const k=b.dataset.kind;if(!/^[0-3]$/.test(k))return;const i=Number(k);b.disabled=!s.editor&&!(s.unlocked&(1<<i));b.classList.toggle('selected',i===s.selected);b.querySelector('b').textContent=names[i];});$('hint').textContent=s.language?'W/A/S/D Select · Q Recall · R Redeploy · Z Maintain · F Detonate · ESC Cancel':"W/A/S/D Select · Q Recall · R Redeploy · Z Maintenance · F Detonate · ESC Cancel";fit();timers();document.body.style.visibility='visible';};
window.TTTDWheelTimers=payload=>{if(!state)return;let s;try{s=typeof payload==='string'?JSON.parse(payload):payload;}catch{return;}if(s&&Number.isFinite(s.exSeconds)){
 state.exSeconds=s.exSeconds;state.exCooling=!!s.exCooling;state.exActive=!!s.exActive;showEX(state);
}charge=s;abilities=s.abilities||abilities;timers();if(state.editor){TTTDChargeHUD.update({...s,show:true,editor:true,layout:{...hudLayout,show:true}});TTTDAbilityHUD.update({...abilities,show:true,editor:true,layout:abilityLayout});const hc=TTTDChargeHUD.getLayout(),ac=TTTDAbilityHUD.getLayout();hudLayout.x=hc.x;hudLayout.y=hc.y;abilityLayout.x=ac.x;abilityLayout.y=ac.y;}};
buttons.forEach(b=>b.onclick=()=>{if(b.dataset.kind==='z')armed=true;choose(b.dataset.kind);});
addEventListener('keyup',e=>{if(e.code==='KeyZ'||e.keyCode===90)armed=true;});addEventListener('keydown',e=>{e.preventDefault();if(e.repeat)return;if(e.code==='Space'||e.keyCode===32||e.key===' '){activateEX();return}const code=e.code||(e.keyCode===27?'Escape':e.keyCode?'Key'+String.fromCharCode(e.keyCode):e.key==='Escape'?'Escape':'Key'+(e.key||'').toUpperCase());if(code==='Escape'){flush();send('close');return;}if(state?.editor)return;const turret=buttons.find(b=>/^[0-3]$/.test(b.dataset.kind)&&'Key'+b.querySelector('kbd')?.textContent===code);const k=turret?turret.dataset.kind:{KeyQ:'q',KeyR:'r',KeyZ:'z',KeyF:'f'}[code];if(k)choose(k);},true);
const guideX=document.createElement('div'),guideY=document.createElement('div');guideX.className=guideY.className='snap-guide';guideX.hidden=guideY.hidden=true;document.body.append(guideX,guideY);
const surfaces=()=>({wheel,hud:TTTDChargeHUD.hud,ability:TTTDAbilityHUD.root});
function snap(which){guideX.hidden=guideY.hidden=true;if(!magnetEnabled)return;const r=surfaces()[which].getBoundingClientRect(),others=Object.entries(surfaces()).filter(([k,e])=>k!==which&&!e.hidden&&!e.closest('[hidden]')).map(([,e])=>e.getBoundingClientRect()),m=TTTDHudMagnet(r,others,innerWidth,innerHeight),a=active();a.x+=m.dx/innerWidth*10000;a.y+=m.dy/innerHeight*10000;if(m.x){guideX.hidden=false;Object.assign(guideX.style,{left:(r.left+m.dx)+'px',top:'0',height:'100vh',width:'1px'});}if(m.y){guideY.hidden=false;Object.assign(guideY.style,{top:(r.top+m.dy)+'px',left:'0',width:'100vw',height:'1px'});}}
for(const [which,el]of Object.entries(surfaces())){el.addEventListener('pointerdown',e=>{if(!state?.editor||e.button!==0)return;e.preventDefault();target=which;const a=active();drag={id:e.pointerId,x:e.clientX,y:e.clientY,lx:a.x,ly:a.y};el.setPointerCapture(e.pointerId);fit();});el.addEventListener('pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;const a=active();a.x=drag.lx+(e.clientX-drag.x)/innerWidth*10000;a.y=drag.ly+(e.clientY-drag.y)/innerHeight*10000;fit();snap(which);fit();schedule();});const stop=()=>{if(drag)flush();drag=null;guideX.hidden=guideY.hidden=true;};el.addEventListener('pointerup',stop);el.addEventListener('pointercancel',stop);el.addEventListener('wheel',e=>{if(!state?.editor)return;e.preventDefault();target=which;active().scale=clamp(active().scale+(e.deltaY<0?5:-5),which==='wheel'?40:50,which==='wheel'?180:200);fit();schedule();},{passive:false});}

let pending=null,lastSent='';
function payload(){return [Math.round(layout.x),Math.round(layout.y),layout.scale,+layout.shade,Math.round(hudLayout.x),Math.round(hudLayout.y),hudLayout.scale,hudLayout.opacity,fixedStyle,+hudLayout.show,Math.round(abilityLayout.x),Math.round(abilityLayout.y),abilityLayout.scale,+abilityLayout.enabled,+!!abilityLayout.vertical,+!!hudLayout.vertical,abilityLayout.opacity||100].join(':');}
function flush(){clearTimeout(pending);pending=null;if(!state?.editor)return;const value=payload();if(value!==lastSent){send('live:'+value);lastSent=value;}}
function schedule(){if(pending===null)pending=setTimeout(flush,80);}
function wire(id,fn,persist=true){document.querySelectorAll('#'+id+' button').forEach(b=>b.onclick=()=>{fn(b.dataset.value);fit();if(persist)flush();});}
wire('edit-target',v=>{target=v;guideX.hidden=guideY.hidden=true;},false);wire('hud-direction',v=>hudLayout.vertical=v==='1');wire('ability-direction',v=>abilityLayout.vertical=v==='1');wire('hud-visible',v=>hudLayout.show=v==='1');wire('ability-visible',v=>abilityLayout.enabled=v==='1');wire('magnet-switch',v=>{magnetEnabled=v==='1';try{localStorage.setItem('tttd-hud-magnet',v)}catch{}},false);
$('scale').oninput=e=>{active().scale=Number(e.target.value);fit();schedule();};$('hud-opacity').oninput=e=>{active().opacity=Number(e.target.value);fit();schedule();};
$('shade-toggle').onchange=e=>{layout.shade=e.target.checked;fit();flush();};
$('reset').onclick=()=>{Object.assign(active(),target==='wheel'?{x:8000,y:5000,scale:100,shade:false}:target==='hud'?{x:5000,y:9100,scale:100,opacity:100,style:fixedStyle,show:true,vertical:false}:{x:5000,y:8300,scale:100,enabled:true,vertical:false,opacity:100});fit();flush();};
$('save').onclick=()=>{flush();send('close');};$('cancel').onclick=()=>{flush();send('close');};addEventListener('resize',fit);addEventListener('contextmenu',e=>e.preventDefault());
})();

;
/* Appearance only; current-save settings and real ingredient/perk names remain authoritative. */
(()=>{'use strict';const theme=document.currentScript?.dataset.theme==='red'?'sf-red':'sf-navy';document.documentElement.dataset.tttdTheme=theme;
const substitutions=[["Dwemer Engineering Workshop","Tactical Engineering Workshop"],['Dwemer Engineering Workshop','Tactical Engineering Workshop'],["드웨머 마도공학","Tactical systems engineering"],["청동 공구","Maintenance tools"],["룬 도선","Power circuits"],["수정 코어","Energy core"],["Arcane circuit online","System connected"],["드웨머풍","Mechanical"]];
function convert(value){let out=value;for(const [from,to]of substitutions)out=out.split(from).join(to);if(out.trim()==='Dwemer')out=out.replace('Dwemer','Mechanical');return out;}
const icon={towers:'<path d="M5 7h14v10H5z M8 4v3m8-3v3M8 17v3m8-3v3M2 10h3m-3 4h3m14-4h3m-3 4h3"/><path d="M9 10h6v4H9z"/>',community:'<path d="M5 4h14v16H5z M8 8h8M8 12h8M8 16h5"/>',settings:'<path d="M4 6h16M4 12h16M4 18h16"/><circle cx="8" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="10" cy="18" r="2"/>'};
for(const button of document.querySelectorAll('.nav')){const span=button.querySelector('span'),shape=icon[button.dataset.tab];if(span&&shape)span.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+shape+'</svg>';}
const crest=document.querySelector('.crest span');if(crest)crest.innerHTML="<svg viewBox=\"0 0 32 32\" xmlns=\"http://www.w3.org/2000/svg\" aria-hidden=\"true\"><g fill=\"none\" stroke=\"#a2ddff\" stroke-width=\"1.8\" stroke-linejoin=\"round\" stroke-linecap=\"round\"><path d=\"M6 3h14l6 6v18H6z\" fill=\"#245f91\"/><path d=\"M20 3v6h6\" fill=\"#3e83b4\"/><rect x=\"9\" y=\"12\" width=\"8\" height=\"6\" rx=\".4\"/><path d=\"M9 21h8M9 20v2M17 20v2\"/></g><g transform=\"translate(11 11) scale(.86)\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.106-3.105c.32-.322.863-.22.983.218a6 6 0 0 1-8.259 7.057l-7.91 7.91a1 1 0 0 1-2.999-3l7.91-7.91a6 6 0 0 1 7.057-8.259c.438.12.54.662.219.984z\" fill=\"#262c31\" stroke=\"#262c31\" stroke-width=\"5\"/><path d=\"M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.106-3.105c.32-.322.863-.22.983.218a6 6 0 0 1-8.259 7.057l-7.91 7.91a1 1 0 0 1-2.999-3l7.91-7.91a6 6 0 0 1 7.057-8.259c.438.12.54.662.219.984z\" fill=\"#262c31\" stroke=\"#f1f5f8\" stroke-width=\"2.1\"/></g></svg>";const brand=document.querySelector('.brand small');if(brand)brand.textContent='TACTICAL CONTROL TABLET · '+(theme==='sf-red'?'RED':'NAVY');
function apply(){const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while((n=walk.nextNode())){if(['SCRIPT','STYLE'].includes(n.parentElement?.tagName))continue;const next=convert(n.nodeValue);if(next!==n.nodeValue)n.nodeValue=next;}}
if(window.TTTDI18n){const original=TTTDI18n.apply;TTTDI18n.apply=function(root,lang){original(root,lang);const title=root.querySelector('.brand h1'),value=lang==='en'?'Tactical Engineering Workshop':"Tactical Engineering Workshop";if(title&&title.textContent!==value)title.textContent=value;apply();};}
let queued=false;new MutationObserver(()=>{if(queued)return;queued=true;queueMicrotask(()=>{queued=false;apply();});}).observe(document.body,{subtree:true,childList:true,characterData:true});apply();
})();

;
(()=>{const metrics={"Rapid": [512, 512, 96, 115, 382, 422], "Heavy": [512, 512, 96, 55, 339, 422], "Howitzer": [512, 512, 82, 77, 332, 422], "LongRange": [512, 512, 94, 88, 393, 422]};function place(img,w,h,cx,cy){const key=(img.getAttribute('src')||'').split('/').pop().split('.')[0],m=metrics[key];if(!m)return;const [iw,ih,l,t,r,b]=m,s=Math.min(w/(r-l),h/(b-t));for(const [k,v]of Object.entries({position:'absolute',width:iw*s+'px',height:ih*s+'px',left:cx-(l+r)/2*s+'px',top:cy-(t+b)/2*s+'px',transform:'none',margin:'0',maxWidth:'none',maxHeight:'none',objectFit:'fill'}))img.style.setProperty(k.replace(/[A-Z]/g,x=>'-'+x.toLowerCase()),v,'important');img.dataset.framed='true';}
function clearPanel(img){if(!img?.dataset.framed)return;for(const k of ['position','width','height','left','top','transform','margin','max-width','max-height','object-fit'])img.style.removeProperty(k);delete img.dataset.framed;}
function fit(){const model=document.getElementById('model'),stage=document.getElementById('image-stage');if(model&&stage){if(model.classList.contains('wrench'))clearPanel(model);else if(stage.classList.contains('blueprint')){clearPanel(model);for(const [k,v]of Object.entries({position:'absolute',width:stage.clientWidth+'px',height:stage.clientHeight+'px',left:'0px',top:'0px',transform:'none',margin:'0',maxWidth:'none',maxHeight:'none',objectFit:'contain'}))model.style.setProperty(k.replace(/[A-Z]/g,x=>'-'+x.toLowerCase()),v,'important');model.dataset.framed='blueprint';model.dataset.reference='sheet-full-stage';}else{const key=(model.getAttribute('src')||'').split('/').pop().split('.')[0],m=metrics[key],ref=metrics.Howitzer;if(m&&ref){const [iw,ih,l,t,r,b]=m;const scale=Math.min((stage.clientWidth-70)/(ref[4]-ref[2]),(stage.clientHeight-145)/(ref[5]-ref[3]));const refBottom=(stage.clientHeight-38)/2+(ref[5]-ref[3])*scale/2;const baseCenter={"Rapid": 213.5, "Heavy": 213.5, "Howitzer": 213.5, "LongRange": 213.5}[key];for(const [k,v]of Object.entries({position:'absolute',width:iw*scale+'px',height:ih*scale+'px',left:stage.clientWidth/2-baseCenter*scale+'px',top:refBottom-b*scale+'px',transform:'none',margin:'0',maxWidth:'none',maxHeight:'none',objectFit:'fill'}))model.style.setProperty(k.replace(/[A-Z]/g,x=>'-'+x.toLowerCase()),v,'important');model.dataset.framed='true';model.dataset.reference='Howitzer';}}}document.querySelectorAll('.petal img').forEach(img=>{const p=img.parentElement,btn=img.closest('.petal'),w=p.clientWidth,h=p.clientHeight;place(img,btn.classList.contains('east')||btn.classList.contains('west')?120:126,124,w/2+(btn.classList.contains('west')?-5:btn.classList.contains('east')?-12:0),h/2+(btn.classList.contains('north')?-5:btn.classList.contains('south')?7:0));});}
document.querySelectorAll('#model,.petal img').forEach(img=>{img.addEventListener('load',fit);new MutationObserver(fit).observe(img,{attributes:true,attributeFilter:['src','class']});});const stage=document.getElementById('image-stage');if(stage)new ResizeObserver(fit).observe(stage);addEventListener('resize',fit);fit();})();
