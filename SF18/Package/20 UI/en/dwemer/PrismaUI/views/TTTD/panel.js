(function(){'use strict';
const $=id=>document.getElementById(id),params=new URLSearchParams(location.search),preview=params.get('preview')==='1';
const acceptsPanelPacket=TTTDProtocol.gate();
let renderedSection='',renderedTower=-1,renderedSettings='';
const towerDisplayOrder=[0,1,3,2]; // Unlock order; native kind and save indices stay stable.
let settingsTab=params.get('settingsTab')==='visual'?'visual':'general';
let state=null,tab=params.get('tab')||'towers',selected=Math.max(0,Math.min(3,Number(params.get('tower'))||0)),noticeTimer=0,busy=false;
// These movable annotations belong to the panel coordinate space, not the image box.
for(const id of ['model-caption-wrap','image-action','stage-status','unlock-badge','plate-code'])document.querySelector('.work-area').append($(id));
const types=[{key:'Rapid',name:"Rapid tower",role:'STANDARD AUTOMATON',desc:"A three-barrel rotary tower that suppresses approaching enemies with sustained fire."},{key:'Heavy',name:"Flame Towers",role:'FLAME DEFENSE AUTOMATON',desc:"A defensive tower that projects sustained flame. It draws nearby enemies away from other towers."},{key:'LongRange',name:"Long-range tower",role:'ARCANE PRECISION AUTOMATON',desc:"A long-range tower that fires crystal-focused ice bolts. It deals heavy damage and slows distant enemies."},{key:'Howitzer',name:"Mortar tower",role:'ARCANE MORTAR AUTOMATON',desc:"A mortar tower that launches fireballs in an arc. Its impact explosions strike clustered enemies."}];
function elem(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}
function text(id,value){$(id).textContent=value;if(id==='stage-status')$(id).hidden=!value;}
function number(value,digits){return Number.isFinite(Number(value))?Number(value).toFixed(digits||0):'—'}
function toast(message){clearTimeout(noticeTimer);text('toast',message);$('toast').classList.add('visible');noticeTimer=setTimeout(()=>$('toast').classList.remove('visible'),3000)}
function command(token){
 if(preview){if(window.tttdPreviewAction)window.tttdPreviewAction(token);return}
 if(typeof window.tttdCommand==='function'){window.tttdCommand(token);return}
 toast("Waiting for workshop connection.");
}
function buy(card,button){if(busy)return;if(!card.canBuy){showTooltip(card,button);command('info:'+card.id);return;}busy=true;button.disabled=true;button.classList.add('busy');command(card.command||('buy:'+card.id));if(!preview)setTimeout(()=>{busy=false;if(state)render()},900)}
const tooltip=document.createElement('aside');tooltip.className='upgrade-tooltip';tooltip.id='upgrade-tooltip';tooltip.hidden=true;tooltip.setAttribute('role','tooltip');document.body.append(tooltip);
const numberTooltip=elem('aside','number-tooltip');numberTooltip.id='number-tooltip';numberTooltip.hidden=true;numberTooltip.setAttribute('role','tooltip');document.body.append(numberTooltip);
let tooltipHideTimer,tooltipAnchor;function hideTooltip(){clearTimeout(tooltipHideTimer);tooltip.hidden=true;numberTooltip.hidden=true;}
function deferHideTooltip(){if(document.activeElement===tooltipAnchor)return;clearTimeout(tooltipHideTimer);tooltipHideTimer=setTimeout(hideTooltip,140);}
numberTooltip.addEventListener('mouseenter',()=>clearTimeout(tooltipHideTimer));numberTooltip.addEventListener('mouseleave',hideTooltip);
tooltip.addEventListener('mouseenter',()=>clearTimeout(tooltipHideTimer));tooltip.addEventListener('mouseleave',hideTooltip);window.addEventListener('resize',hideTooltip);document.addEventListener('keydown',event=>{if(event.key==='Escape')hideTooltip();});
function showTooltip(card,button){
 numberTooltip.hidden=true;tooltipAnchor=button;
 tooltip.textContent='';tooltip.append(elem('h4','',card.label));const capped=card.max&&card.rank>=card.max;
 if(capped)tooltip.append(elem('div','',"Maximum rank"));
 else{const req=elem('div','requirements');(card.requirements||[]).forEach(r=>req.append(elem('div',r.met?'good':'bad',(r.met?'✓ ':'◇ ')+r.label)));tooltip.append(req);const costs=elem('div','costs');if(card.points)costs.append(elem('div',state.points.available>=card.points?'good':'bad',(state.points.available>=card.points?"✓ ":"◇ ")+"Growth points "+state.points.available+' / '+card.points));else costs.append(elem('div','good',"✓ No growth points required"));(card.cost||[]).forEach(c=>costs.append(elem('div',c.have>=c.need?'good':'bad',(c.have>=c.need?'✓ ':'◇ ')+c.name+' '+c.have+' / '+c.need)));tooltip.append(costs);if(!card.points&&!(card.cost||[]).length)tooltip.append(elem('div','',"No additional materials"));}
 clearTimeout(tooltipHideTimer);tooltip.hidden=false;window.TTTDI18n?.apply(tooltip,state.settings?.language||'ko');
 const r=button.getBoundingClientRect(),panel=document.querySelector('.tablet').getBoundingClientRect(),gap=10;
 const bounds={left:Math.max(gap,panel.left+gap),top:Math.max(gap,panel.top+gap),right:Math.min(innerWidth-gap,panel.right-gap),bottom:Math.min(innerHeight-gap,panel.bottom-gap)};
 tooltip.style.maxWidth=Math.max(80,bounds.right-bounds.left)+'px';tooltip.style.maxHeight=Math.max(40,bounds.bottom-bounds.top)+'px';
 const w=tooltip.offsetWidth,h=tooltip.offsetHeight;let x=r.right+gap,y=r.top;
 if(x+w>bounds.right)x=r.left-w-gap;
 // Lower rows open upwards; the final clamp also handles narrow or scaled views.
 if(y+h>bounds.bottom)y=r.top-h-gap;
 x=Math.max(bounds.left,Math.min(x,bounds.right-w));y=Math.max(bounds.top,Math.min(y,bounds.bottom-h));
 tooltip.style.left=x+'px';tooltip.style.top=y+'px';
}
function positionNumberTooltip(anchor){
 const r=anchor.getBoundingClientRect(),p=document.querySelector('.tablet').getBoundingClientRect(),g=10;
 const b={left:Math.max(g,p.left+g),top:Math.max(g,p.top+g),right:Math.min(innerWidth-g,p.right-g),bottom:Math.min(innerHeight-g,p.bottom-g)};
 numberTooltip.style.maxWidth=Math.max(80,b.right-b.left)+'px';numberTooltip.style.maxHeight=Math.max(40,b.bottom-b.top)+'px';
 const w=numberTooltip.offsetWidth,h=numberTooltip.offsetHeight;let x=r.left,y=r.bottom+8;if(y+h>b.bottom)y=r.top-h-8;
 numberTooltip.style.left=Math.max(b.left,Math.min(x,b.right-w))+'px';numberTooltip.style.top=Math.max(b.top,Math.min(y,b.bottom-h))+'px';
}
function showNumberTooltip(data,anchor){
 clearTimeout(tooltipHideTimer);tooltip.hidden=true;tooltipAnchor=anchor;numberTooltip.textContent='';numberTooltip.append(elem('h4','',"Values by rank"));
 const row=elem('div','number-stage-values');data.stages.forEach((value,index)=>{if(index)row.append(document.createTextNode(' / '));row.append(elem('span',index===data.rank-1?'current-stage':index<data.rank?'completed-stage':index===data.rank?'next-stage':'future-stage',value));});numberTooltip.append(row,elem('small','',data.rank?"Current "+data.rank+"rank":"Base value / no investment"));numberTooltip.hidden=false;window.TTTDI18n?.apply(numberTooltip,state.settings?.language||'ko');positionNumberTooltip(anchor);
}
function descriptionNode(card){
 const paragraph=elem('p');if(!card.descriptionParts){paragraph.textContent=card.description||'';return paragraph;}
 for(const data of card.descriptionParts){if(typeof data==='string'){paragraph.append(document.createTextNode(data));continue;}
  const value=elem('span','applied-value',data.value);value.tabIndex=0;value.setAttribute('aria-describedby','number-tooltip');value.setAttribute('aria-label',data.value+" · Values by rank "+data.stages.join(' / '));
  value.addEventListener('mouseenter',()=>showNumberTooltip(data,value));value.addEventListener('focus',()=>showNumberTooltip(data,value));value.addEventListener('mouseleave',deferHideTooltip);value.addEventListener('blur',hideTooltip);paragraph.append(value);
 }return paragraph;
}
function towerTabLabel(i){const label=elem('span','tower-tab-label');label.append(elem('span','tower-tab-name',['Rapid','Flame','Long-range','Mortar'][i]),elem('span','tower-tab-type','tower'));return label;}
function presentCard(original){const card={...original,requirements:original.requirements?.map(r=>({...r,label:r.label.replace(/TTTD\s*/g,'')}))},r=Math.min(2,Math.max(0,Number(card.rank)||0)),words={"blast": "Blast radius increase: power attacks / destruction 280, detonation ", "heal": "On redeployment, restores ", "healEnd": " of each tower's maximum HP. Lifetime and maintenance effects are preserved.", "recall": "Recall cooldown: ", "recallEnd": ". Starts after a successful recall; excess charges are discarded."},names=["Detonation Extension Protocol", "Redeployment Recovery Routine", "Recall Cycle Optimization"];
if(card.id==='tactical_blast'){card.label=names[0];card.descriptionParts=[words.blast,{value:String([300,320,380][r]),stages:['320','380'],rank:r}];}
if(card.id==='tactical_redeploy'){card.label=names[1];card.descriptionParts=[words.heal,{value:String(10*r)+'%',stages:['10%','20%'],rank:r},words.healEnd];}
if(card.id==='tactical_recall'){card.label=names[2];card.descriptionParts=[words.recall,{value:String(20-2*r)+"s",stages:['18'+"s",'16'+"s"],rank:r},words.recallEnd];}return card;}
function cardNode(card){card=presentCard(card);
 const box=elem('article','upgrade-card'),heading=elem('h4');heading.append(elem('span','',card.label),elem('span','rank',card.max?'('+number(card.rank)+' / '+number(card.max)+')':''));box.append(heading,descriptionNode(card));
 const button=elem('button','buy',card.canBuy?(card.cta||"Upgrade"):(card.max&&card.rank>=card.max?"Maximum rank":"Requirements"));button.setAttribute('aria-disabled',String(busy));button.dataset.upgradeState=card.canBuy?'available':(card.rank>=card.max?'maximum':'requirements');button.setAttribute('aria-describedby','upgrade-tooltip');button.addEventListener('click',()=>buy(card,button));button.addEventListener('mouseenter',()=>showTooltip(card,button));button.addEventListener('focus',()=>showTooltip(card,button));button.addEventListener('mouseleave',deferHideTooltip);button.addEventListener('blur',hideTooltip);box.append(button);return box;
}
function stat(label,value,unit){const n=elem('div','stat');n.append(elem('span','',label));const v=elem('strong','',value);n.append(v);if(unit)n.append(elem('small','',unit));return n}
let imageCommand=null;
function modelImage(key,alt,blueprint=false){const image=$('model');image.classList.toggle('wrench',key==='Wrench');const asset=key+(blueprint?'_Blueprint.png':'.png');$('image-stage').classList.toggle('blueprint',blueprint);$('plate-code').hidden=blueprint;$('model-caption-wrap').hidden=blueprint;if(image.dataset.key!==asset){image.dataset.key=asset;image.src='images/'+asset+'?v=cp111-heavyglow-dwemer';image.alt=alt+(blueprint?" locked blueprint":'')}image.onload=()=>image.style.visibility='visible';image.onerror=()=>image.style.visibility='hidden';}
function render(){
 if(!state)return;
 $('smith').title="Highest attained base Smithing skill";$('enchant').title="Highest attained base Enchanting skill";text('smith',number(state.skills.smithing));text('enchant',number(state.skills.enchanting));text('sum',number(state.skills.smithing+state.skills.enchanting));text('player-level',"Character Lv. "+number(state.playerLevel));text('points-left',number(state.points.available));text('points-ledger',"Spent "+number(state.points.spent)+" / earned "+number(state.points.earned)+" / cap 50");
 text('connection',preview?"Preview / sample data":"Workshop connected");$('preview-tag').hidden=!preview;
 hideTooltip();

 if(!document.querySelector('.ex-live'))document.querySelectorAll('.nav').forEach(n=>n.classList.toggle('active',n.dataset.tab===((tab==='global'||tab==='wrench'||tab==='tactics')?'community':tab)));document.querySelector('.work-area').dataset.section=tab;
 const picker=$('tower-picker');picker.textContent='';picker.hidden=false;
 if(tab==='global'||tab==='wrench'||tab==='tactics'){[['global',"Towers"],['wrench',"Maintenance"],['tactics',"Tactics"]].forEach(([id,label])=>{const button=elem('button','tower-choice'+(tab===id?' active':''),label);button.title=label;button.setAttribute('aria-label',label);button.dataset.category=id;button.addEventListener('click',()=>{tab=id;render();});picker.append(button);});}
 else if(tab==='settings'){[['general',"General settings"],['hud',"HUD settings"],['visual',"Visual settings"]].forEach(([id,label])=>{const button=elem('button','tower-choice'+(settingsTab===id?' active':''),label);button.dataset.settingsTab=id;button.setAttribute('aria-pressed',String(settingsTab===id));button.addEventListener('click',()=>{if(id==='hud'){command('wheel:edit');return;}settingsTab=id;render();});picker.append(button);});}
 else if(tab==='towers')towerDisplayOrder.forEach((i,displayIndex)=>{const tower=state.towers[i],b=elem('button','tower-choice'+(i===selected?' active':'')+(tower.unlocked?'':' locked'));b.dataset.kind=String(i);b.append(elem('small','',String(displayIndex+1).padStart(2,'0')),towerTabLabel(i));b.addEventListener('click',()=>{selected=i;render()});picker.append(b)});
 const materials=$('materials');materials.textContent='';state.materials.forEach(m=>{const n=elem('div','material material-'+m.id);n.append(elem('i','ingot'),elem('span','',m.name),elem('b','',number(m.count)));materials.append(n)});

 const navigationChanged=renderedSection!==tab||renderedTower!==selected||renderedSettings!==settingsTab;renderedSection=tab;renderedTower=selected;renderedSettings=settingsTab;
 text('management-note','');const stats=$('stats'),list=$('upgrades');stats.textContent='';list.textContent='';imageCommand=null;$('image-action').hidden=true;text('stage-status','');$('stage-status').classList.remove('resupply');$('stage-status').removeAttribute('role');$('stage-status').removeAttribute('tabindex');$('stage-status').removeAttribute('aria-disabled');
 let cards=[];
 if(tab==='towers'){
  const t=state.towers[selected],meta=types[selected];modelImage(meta.key,meta.name,!t.unlocked);text('stage-status',t.unlocked?"Unlocked":"Locked design");text('section-title',"Tower designs");text('section-eyebrow','AUTOMATON SCHEMATICS');text('plate-code','TT · '+String(towerDisplayOrder.indexOf(selected)+1).padStart(2,'0'));text('role',meta.role);text('model-name',meta.name);text('model-description',meta.desc);text('unlock-badge',t.unlocked?"Available design":"Unlock required");$('unlock-badge').classList.toggle('locked',!t.unlocked);text('model-caption',"Dwemer arcane engineering / "+meta.name);
  stats.append(stat(selected===1?"Flame damage":"Current damage",number(t.damage,1),selected===1?" / s":" / shot"),selected===1?stat("Taunt radius",number(t.tauntRange),'units'):stat("Fire rate",number(t.rate,1),"shots/s"),stat("Relative range",number(t.rangePct),'%'),stat("Tower durability",number(t.durability),'HP'));
  text('management-note',["Physical damage","Magic + fire damage / 3s burst, 0.5s rest / taunts on attack","Magic + frost damage / slows targets","Magic + fire damage / area explosion"][selected]+'');
  text('scaling',"Damage scaling: highest base skills / base damage x [1 + (Smithing "+number(state.skills.smithing)+" + Enchanting "+number(state.skills.enchanting)+") / 100] before target resistance");
  cards=state.upgrades.filter(c=>c.group==='tower'&&c.kind===selected);
  if(!t.unlocked){
   cards=[];const locked=elem('div','locked-list');locked.append(elem('strong','',selected===0?"Claim your starter design":"Locked tower design"),elem('p','',selected===0?"Click the blueprint to claim the unified deployment and selection powers once, then open the upgrades.":"Unlock the blueprint to select this tower in the wheel and access its upgrades."));list.append(locked);
   if(selected===0){imageCommand='claim:rapid';text('image-action-label',"Click blueprint / claim starter spell");$('image-action').disabled=busy;}
   else{const unlock=state.upgrades.find(c=>c.id==='unlock_'+selected);if(unlock){imageCommand='buy:'+unlock.id;text('image-action-label',unlock.canBuy?"Click blueprint to unlock with materials":"Locked / requirements not met");$('image-action').disabled=!unlock.canBuy||busy;cards.push({...unlock,canBuy:false,reason:"Unlock through the blueprint"});}}
   $('image-action').hidden=false;
  }else cards=cards.filter(c=>!c.id.startsWith('unlock_'));
 }else if(tab==='global'){
  modelImage('Wrench',"Engineering wrench");text('stage-status',state.wrenchClaimed?"Reissue (5,000 gold)":"Maintenance tool available");$('image-action').hidden=false;$('image-action').disabled=!!state.wrenchClaimed||busy;imageCommand=state.wrenchClaimed?null:'claim:wrench';text('image-action-label',state.wrenchClaimed?"Wrench / Tower Management granted":"Claim wrench / Tower Management");text('section-title',"Shared tower upgrades");text('section-eyebrow','SHARED ENGINEERING');text('plate-code','TT · CORE');text('role','COMMON AUTOMATON SYSTEMS');text('model-name',"Shared tower upgrades");text('model-description',"Improve deployment capacity, shared lifetime and shared durability. Applies to every tower.");text('unlock-badge',"Shared investment");$('unlock-badge').classList.remove('locked');text('model-caption',"Rune circuits / crystal core / maintenance tools");
  stats.append(stat("Deployment capacity",state.capacity," / 3 towers"),stat("Shared base lifetime",number(state.baseLifetime),"s"),stat("Shared tower durability",'+'+number(state.sharedDurability.flat),'HP'),stat("Shared tower durability",'+'+number(state.sharedDurability.percent),'%'));
  text('scaling',"Start: 1 tower / 30s | One point per level / all upgrades cost 50 points");cards=state.upgrades.filter(c=>c.group==='global');
 }else if(tab==='wrench'){
  modelImage('Wrench',"Engineering wrench");text('section-title',"TTTD Tower Management");text('section-eyebrow','TOWER MAINTENANCE');text('plate-code','TT · TOOL');text('role','ARCANE MAINTENANCE');text('model-name',"TTTD Tower Management");text('model-description',"Wrench attacks and Tower Management share buff strength and duration. Maintenance refreshes lifetime and restores durability.");text('unlock-badge',"TTTD Tower Management");text('model-caption',"Bronze tools / rune circuits / crystal core");
  text('stage-status',state.wrenchClaimed?"Reissue (5,000 gold)":"Wrench / Tower Management awaiting claim");$('image-action').hidden=false;$('image-action').disabled=state.wrenchClaimed||busy;imageCommand=state.wrenchClaimed?null:'claim:wrench';text('image-action-label',state.wrenchClaimed?"Wrench / Tower Management granted":"Claim wrench / Tower Management");
  stats.append(stat("Tower damage bonus",'+'+number(state.wrench.amount),'%'),stat("Tower buff duration",number(state.wrench.duration),"s"),stat("Per-tower cooldown",'60',"s"),stat("Overdrive cooldown",'60',"s"));
  text('scaling',"Maintenance durability restoration: "+number(state.repairPercent)+"% / individual and fleet cooldowns are independent");cards=state.upgrades.filter(c=>c.group==='maintenance');
 }else if(tab==='tactics'){
  modelImage('Rapid',"Tactical operations");text('section-title',"Tactics");text('section-eyebrow','TACTICAL OPERATIONS');text('plate-code','TT · TACTICS');text('role','DETONATE · REDEPLOY · RECALL');text('model-name',"Tactical operations");text('model-description',"Upgrade detonation range, redeployment repair and recall cooldown.");text('unlock-badge',"Tactics investment");$('unlock-badge').classList.remove('locked');text('model-caption',"Detonate · Redeploy · Recall");
  const t=state.tactics||{blastRadius:300,redeployRepair:0,recallCooldown:20};stats.append(stat("Detonation blast radius",number(t.blastRadius),'units'),stat("Redeployment healing",number(t.redeployRepair),'%'),stat("Redeployment cooldown",'5',"s"),stat("Recall cooldown",number(t.recallCooldown),"s"));text('scaling',"Cooldown begins only after recall / no charge overflow");cards=state.upgrades.filter(c=>c.group==='tactics');
 }else if(tab==='settings'){
  const options=state.settings||{language:'ko',damagePercent:100,durabilityPercent:100,durabilitySupported:false};
  modelImage('Wrench',"Settings");text('section-title',"Settings");text('section-eyebrow','WORKSHOP SETTINGS');text('plate-code','TT · CONFIG');text('role','WORKSHOP SETTINGS');text('model-name',"Workshop settings");text('model-description',"Adjust gameplay, visuals and HUD layout. Settings are stored with your save.");text('unlock-badge',"Settings");text('model-caption',"Workshop settings");text('scaling',"Damage multiplier also applies after skills, upgrades and buffs.");
  stats.append(stat("Damage multiplier",options.damagePercent,'%'),stat("Durability multiplier",options.durabilityPercent,'%'),stat("Range display",options.rangeDisplay?'ON':'OFF',''),stat("Placement preview",options.placementPreview===false?'OFF':'ON',''));
  function row(label,control,note){const box=elem('div','setting-row'),heading=elem('label','',label);if(control.id)heading.htmlFor=control.id;box.append(heading,control);if(note)box.append(elem('div','setting-note',note));list.append(box);return heading;}
  function settingSwitch(id,value,token){const group=elem('div','setting-segments');group.id=id;group.setAttribute('role','group');[false,true].forEach(on=>{const b=elem('button','',on?'ON':'OFF');b.dataset.value=on?'1':'0';b.setAttribute('aria-pressed',String(on===value));b.addEventListener('click',()=>{if(on!==value)command(token+(on?'1':'0'));});group.append(b)});return group;}
  if(settingsTab==='general'){
  function range(id,label,value,min,max,enabled,token,note){const input=elem('input');input.type='range';input.id=id;input.min=min;input.max=max;input.step=5;input.value=value;input.disabled=!enabled;const heading=row(label,input,note),output=elem('output','',value+'%');heading.append(output);input.addEventListener('input',()=>{output.textContent=input.value+'%';if(id==='setting-interface-volume')parent.postMessage({type:'tttd-interface-volume',value:Number(input.value)},location.origin)});input.addEventListener('change',()=>command(token+input.value));}
  range('setting-damage',"Tower damage",options.damagePercent,25,500,true,'settings:damage:',"Default: 100%");
  range('setting-durability',"Tower durability",options.durabilityPercent,25,500,!!options.durabilitySupported,'settings:durability:',"Multiplier applied to base tower durability.");
  range('setting-interface-volume',"Interface volume",options.interfaceVolume??80,0,100,true,'settings:interface_volume:',"Voice and interface effects are adjusted together.");

  }else{
  const rangeToggle=settingSwitch('setting-range',!!options.rangeDisplay,'settings:range:');row("All tower ranges",rangeToggle,"Cyan maximum range / red mortar minimum range / translucent solid lines");
  const previewToggle=settingSwitch('setting-preview',options.placementPreview!==false,'settings:preview:');row("Tower placement preview",previewToggle,"Shows the location where a tower will be deployed.");

  const hologram=settingSwitch('setting-hologram',options.hologramDisplay!==false,'settings:hologram:');row("Installation blueprint hologram",hologram,"Shows the blueprint while deployment is drawn. Deployment and layout files are preserved.");

  }
 }
 if(navigationChanged)list.scrollTop=0;
 $('image-stage').classList.toggle('has-action',!$('image-action').hidden);cards.forEach(c=>list.append(cardNode(c)));if(!list.children.length)list.append(elem('div','empty',"No upgrades to display."));
 if((tab==='global'||tab==='wrench')&&state.wrenchClaimed){const badge=$('stage-status'),gold=state.materials.find(m=>m.id==='gold')?.count||0;badge.classList.add('resupply');badge.setAttribute('role','button');badge.tabIndex=0;badge.setAttribute('aria-disabled',String(busy||gold<5000));}
 window.TTTDPanelLayout?.setTab(tab);window.TTTDI18n?.apply(document.querySelector('.tablet'),state.settings?.language||'ko');
 if(tab==='global'||tab==='wrench')text('management-note',"Wrench attacks and Tower Management refresh the buff while keeping independent cooldowns.");window.TTTDI18n?.apply(document.querySelector('.tablet'),state.settings?.language||'ko');
}
function resupply(){if(!state?.wrenchClaimed||!['global','wrench'].includes(tab)||busy||$('stage-status').getAttribute('aria-disabled')==='true')return;busy=true;command('resupply:wrench');if(!preview)setTimeout(()=>{busy=false;if(state)render()},900);}
$('stage-status').addEventListener('click',resupply);$('stage-status').addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();resupply();}});
$('model').addEventListener('click',()=>{if(imageCommand&&!$('image-action').disabled)$('image-action').click();});
$('image-action').addEventListener('click',()=>{if(busy||!imageCommand||$('image-action').disabled)return;busy=true;$('image-action').disabled=true;command(imageCommand);if(!preview)setTimeout(()=>{busy=false;if(state)render()},900)});
window.TTTDPanelUpdate=function(raw){try{const next=typeof raw==='string'?JSON.parse(raw):raw;if(!acceptsPanelPacket(next))return;if(!next||!Array.isArray(next.towers)||next.towers.length!==4||!next.points||!Array.isArray(next.upgrades))return;state=next;state.settings={...state.settings,language:window.TTTDInstalledLanguage||'ko'};busy=false;render();if(next.message)toast(next.message)}catch(e){text('connection',"Data check required")}};
window.TTTDPanelNotice=toast;
window.TTTDPanelNavigate=function(next,index){tab=next==='community'?'global':next;if(Number.isInteger(index))selected=Math.max(0,Math.min(3,index));render();};
document.querySelectorAll('.nav').forEach(n=>n.addEventListener('click',()=>{tab=n.dataset.tab==='community'?'global':n.dataset.tab;render()}));$('close').addEventListener('click',()=>command('close'));document.addEventListener('keydown',e=>{if((e.key==='Escape'||e.code==='Escape'||e.keyCode===27)){e.preventDefault();e.stopPropagation();command('close')}});
if(preview){const script=document.createElement('script');script.src='panel-preview.js';document.head.append(script)}else{let tries=0;const wait=setInterval(()=>{if(typeof window.tttdCommand==='function'){clearInterval(wait);command('refresh')}else if(++tries>=100){clearInterval(wait);text('connection',"Workshop connection check required")}},100)}
})();





(()=>{let last=0;document.addEventListener('mouseover',e=>{if(e.target.closest('button')&&performance.now()-last>120){last=performance.now();parent.postMessage({type:'tttd-audio-fx',key:'hover'},location.origin)}},true)})();
