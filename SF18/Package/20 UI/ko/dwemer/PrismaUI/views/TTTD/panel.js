(function(){'use strict';
const $=id=>document.getElementById(id),params=new URLSearchParams(location.search),preview=params.get('preview')==='1';
const acceptsPanelPacket=TTTDProtocol.gate();
let renderedSection='',renderedTower=-1,renderedSettings='';
const towerDisplayOrder=[0,1,3,2]; // Unlock order; native kind and save indices stay stable.
let settingsTab=params.get('settingsTab')==='visual'?'visual':'general';
let state=null,tab=params.get('tab')||'towers',selected=Math.max(0,Math.min(3,Number(params.get('tower'))||0)),noticeTimer=0,busy=false;
// These movable annotations belong to the panel coordinate space, not the image box.
for(const id of ['model-caption-wrap','image-action','stage-status','unlock-badge','plate-code'])document.querySelector('.work-area').append($(id));
const types=[{key:'Rapid',name:'연사형 포탑',role:'STANDARD AUTOMATON',desc:'회전식 세 총열을 사용하는 기본형. 지속적인 사격으로 접근하는 적을 저지합니다.'},{key:'Heavy',name:'방사형 포탑',role:'FLAME DEFENSE AUTOMATON',desc:'화염을 연속으로 뿜는 방어형. 범위 내 적을 도발하여 다른 포탑을 보호합니다.'},{key:'LongRange',name:'장거리형 포탑',role:'ARCANE PRECISION AUTOMATON',desc:'수정으로 집속한 얼음화살을 발사하는 장거리형. 먼 적에게 강한 피해와 둔화를 가합니다.'},{key:'Howitzer',name:'박격포형 포탑',role:'ARCANE MORTAR AUTOMATON',desc:'화염구를 곡선으로 발사하는 박격포형. 착탄 지점의 폭발로 밀집한 적을 공격합니다.'}];
function elem(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}
function text(id,value){$(id).textContent=value;if(id==='stage-status')$(id).hidden=!value;}
function number(value,digits){return Number.isFinite(Number(value))?Number(value).toFixed(digits||0):'—'}
function toast(message){clearTimeout(noticeTimer);text('toast',message);$('toast').classList.add('visible');noticeTimer=setTimeout(()=>$('toast').classList.remove('visible'),3000)}
function command(token){
 if(preview){if(window.tttdPreviewAction)window.tttdPreviewAction(token);return}
 if(typeof window.tttdCommand==='function'){window.tttdCommand(token);return}
 toast('작업대 연결을 기다리는 중입니다.');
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
 if(capped)tooltip.append(elem('div','','최대 단계'));
 else{const req=elem('div','requirements');(card.requirements||[]).forEach(r=>req.append(elem('div',r.met?'good':'bad',(r.met?'✓ ':'◇ ')+r.label)));tooltip.append(req);const costs=elem('div','costs');if(card.points)costs.append(elem('div',state.points.available>=card.points?'good':'bad',(state.points.available>=card.points?'✓ ':'◇ ')+'성장 포인트 '+state.points.available+' / '+card.points));else costs.append(elem('div','good','✓ 성장 포인트 소모 없음'));(card.cost||[]).forEach(c=>costs.append(elem('div',c.have>=c.need?'good':'bad',(c.have>=c.need?'✓ ':'◇ ')+c.name+' '+c.have+' / '+c.need)));tooltip.append(costs);if(!card.points&&!(card.cost||[]).length)tooltip.append(elem('div','','추가 재료 없음'));}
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
 clearTimeout(tooltipHideTimer);tooltip.hidden=true;tooltipAnchor=anchor;numberTooltip.textContent='';numberTooltip.append(elem('h4','','단계별 수치'));
 const row=elem('div','number-stage-values');data.stages.forEach((value,index)=>{if(index)row.append(document.createTextNode(' / '));row.append(elem('span',index===data.rank-1?'current-stage':index<data.rank?'completed-stage':index===data.rank?'next-stage':'future-stage',value));});numberTooltip.append(row,elem('small','',data.rank?'현재 '+data.rank+'단계':'현재 기본값 · 미투자'));numberTooltip.hidden=false;window.TTTDI18n?.apply(numberTooltip,state.settings?.language||'ko');positionNumberTooltip(anchor);
}
function descriptionNode(card){
 const paragraph=elem('p');if(!card.descriptionParts){paragraph.textContent=card.description||'';return paragraph;}
 for(const data of card.descriptionParts){if(typeof data==='string'){paragraph.append(document.createTextNode(data));continue;}
  const value=elem('span','applied-value',data.value);value.tabIndex=0;value.setAttribute('aria-describedby','number-tooltip');value.setAttribute('aria-label',data.value+' · 단계별 수치 '+data.stages.join(' / '));
  value.addEventListener('mouseenter',()=>showNumberTooltip(data,value));value.addEventListener('focus',()=>showNumberTooltip(data,value));value.addEventListener('mouseleave',deferHideTooltip);value.addEventListener('blur',hideTooltip);paragraph.append(value);
 }return paragraph;
}
function presentCard(original){const card={...original,requirements:original.requirements?.map(r=>({...r,label:r.label.replace(/TTTD\s*/g,'')}))},r=Math.min(2,Math.max(0,Number(card.rank)||0)),words={"blast": "폭발 반경 증가: 강타·파괴 280, 전폭 ", "heal": "재배치 시 각 포탑 최대 HP의 ", "healEnd": "를 회복합니다. 수명과 정비 상태는 유지됩니다.", "recall": "회수 쿨타임: ", "recallEnd": ". 실제 회수 후 시작하며 초과 충전은 지급하지 않습니다."},names=["전폭 확장 프로토콜", "재배치 복구 루틴", "회수 사이클 최적화"];
if(card.id==='tactical_blast'){card.label=names[0];card.descriptionParts=[words.blast,{value:String([300,320,380][r]),stages:['320','380'],rank:r}];}
if(card.id==='tactical_redeploy'){card.label=names[1];card.descriptionParts=[words.heal,{value:String(10*r)+'%',stages:['10%','20%'],rank:r},words.healEnd];}
if(card.id==='tactical_recall'){card.label=names[2];card.descriptionParts=[words.recall,{value:String(20-2*r)+"초",stages:['18'+"초",'16'+"초"],rank:r},words.recallEnd];}return card;}
function cardNode(card){card=presentCard(card);
 const box=elem('article','upgrade-card'),heading=elem('h4');heading.append(elem('span','',card.label),elem('span','rank',card.max?'('+number(card.rank)+' / '+number(card.max)+')':''));box.append(heading,descriptionNode(card));
 const button=elem('button','buy',card.canBuy?(card.cta||'강화하기'):(card.max&&card.rank>=card.max?'최대 단계':'조건 확인'));button.setAttribute('aria-disabled',String(busy));button.dataset.upgradeState=card.canBuy?'available':(card.rank>=card.max?'maximum':'requirements');button.setAttribute('aria-describedby','upgrade-tooltip');button.addEventListener('click',()=>buy(card,button));button.addEventListener('mouseenter',()=>showTooltip(card,button));button.addEventListener('focus',()=>showTooltip(card,button));button.addEventListener('mouseleave',deferHideTooltip);button.addEventListener('blur',hideTooltip);box.append(button);return box;
}
function stat(label,value,unit){const n=elem('div','stat');n.append(elem('span','',label));const v=elem('strong','',value);n.append(v);if(unit)n.append(elem('small','',unit));return n}
let imageCommand=null;
function modelImage(key,alt,blueprint=false){const image=$('model');image.classList.toggle('wrench',key==='Wrench');const asset=key+(blueprint?'_Blueprint.png':'.png');$('image-stage').classList.toggle('blueprint',blueprint);$('plate-code').hidden=blueprint;$('model-caption-wrap').hidden=blueprint;if(image.dataset.key!==asset){image.dataset.key=asset;image.src='images/'+asset+'?v=cp111-heavyglow-dwemer';image.alt=alt+(blueprint?' 미해금 청사진':'')}image.onload=()=>image.style.visibility='visible';image.onerror=()=>image.style.visibility='hidden';}
function render(){
 if(!state)return;
 $('smith').title='최고 도달 기본 제련 숙련도';$('enchant').title='최고 도달 기본 마법부여 숙련도';text('smith',number(state.skills.smithing));text('enchant',number(state.skills.enchanting));text('sum',number(state.skills.smithing+state.skills.enchanting));text('player-level','캐릭터 Lv. '+number(state.playerLevel));text('points-left',number(state.points.available));text('points-ledger','사용 '+number(state.points.spent)+' / 획득 '+number(state.points.earned)+' · 상한 50');
 text('connection',preview?'미리보기 · 샘플 데이터':'작업대 연결됨');$('preview-tag').hidden=!preview;
 hideTooltip();

 if(!document.querySelector('.ex-live'))document.querySelectorAll('.nav').forEach(n=>n.classList.toggle('active',n.dataset.tab===((tab==='global'||tab==='wrench'||tab==='tactics')?'community':tab)));document.querySelector('.work-area').dataset.section=tab;
 const picker=$('tower-picker');picker.textContent='';picker.hidden=false;
 if(tab==='global'||tab==='wrench'||tab==='tactics'){[['global','포탑'],['wrench','정비'],['tactics','전술']].forEach(([id,label])=>{const button=elem('button','tower-choice'+(tab===id?' active':''),label);button.title=label;button.setAttribute('aria-label',label);button.dataset.category=id;button.addEventListener('click',()=>{tab=id;render();});picker.append(button);});}
 else if(tab==='settings'){[['general','기본 설정'],['hud','HUD 설정'],['visual','시각 설정']].forEach(([id,label])=>{const button=elem('button','tower-choice'+(settingsTab===id?' active':''),label);button.dataset.settingsTab=id;button.setAttribute('aria-pressed',String(settingsTab===id));button.addEventListener('click',()=>{if(id==='hud'){command('wheel:edit');return;}settingsTab=id;render();});picker.append(button);});}
 else if(tab==='towers')towerDisplayOrder.forEach((i,displayIndex)=>{const tower=state.towers[i],b=elem('button','tower-choice'+(i===selected?' active':'')+(tower.unlocked?'':' locked'));b.dataset.kind=String(i);b.append(elem('small','',String(displayIndex+1).padStart(2,'0')),elem('span','',types[i].name.replace(' 포탑','')));b.addEventListener('click',()=>{selected=i;render()});picker.append(b)});
 const materials=$('materials');materials.textContent='';state.materials.forEach(m=>{const n=elem('div','material material-'+m.id);n.append(elem('i','ingot'),elem('span','',m.name),elem('b','',number(m.count)));materials.append(n)});

 const navigationChanged=renderedSection!==tab||renderedTower!==selected||renderedSettings!==settingsTab;renderedSection=tab;renderedTower=selected;renderedSettings=settingsTab;
 text('management-note','');const stats=$('stats'),list=$('upgrades');stats.textContent='';list.textContent='';imageCommand=null;$('image-action').hidden=true;text('stage-status','');$('stage-status').classList.remove('resupply');$('stage-status').removeAttribute('role');$('stage-status').removeAttribute('tabindex');$('stage-status').removeAttribute('aria-disabled');
 let cards=[];
 if(tab==='towers'){
  const t=state.towers[selected],meta=types[selected];modelImage(meta.key,meta.name,!t.unlocked);text('stage-status',t.unlocked?'해금 완료':'잠긴 설계');text('section-title','포탑 설계');text('section-eyebrow','AUTOMATON SCHEMATICS');text('plate-code','TT · '+String(towerDisplayOrder.indexOf(selected)+1).padStart(2,'0'));text('role',meta.role);text('model-name',meta.name);text('model-description',meta.desc);text('unlock-badge',t.unlocked?'사용 가능한 설계':'해금 필요');$('unlock-badge').classList.toggle('locked',!t.unlocked);text('model-caption','드웨머 마도공학 · '+meta.name);
  stats.append(stat(selected===1?'방사 피해량':'현재 피해량',number(t.damage,1),selected===1?' / 초':' / 발'),selected===1?stat('도발 범위',number(t.tauntRange),'units'):stat('연사 속도',number(t.rate,1),'발/초'),stat('기준 대비 사거리',number(t.rangePct),'%'),stat('포탑 내구도',number(t.durability),'HP'));
  text('management-note',['물리 피해','마법 + 화염 피해 · 3초 방사 / 0.5초 휴식 · 공격 시 도발','마법 + 냉기 피해 · 둔화','마법 + 화염 피해 · 범위 폭발'][selected]+'');
  text('scaling','피해 보정: 최고 기본 숙련도 기준 · 기본 피해 × [1 + (제련 '+number(state.skills.smithing)+' + 마법부여 '+number(state.skills.enchanting)+') / 100] · 적 저항 적용 전');
  cards=state.upgrades.filter(c=>c.group==='tower'&&c.kind===selected);
  if(!t.unlocked){
   cards=[];const locked=elem('div','locked-list');locked.append(elem('strong','',selected===0?'기본 설계 수령 대기':'미해금 포탑 설계'),elem('p','',selected===0?'청사진을 누르면 통합 포탑 설치 주문과 선택 능력을 무료로 1회 받고 업그레이드 목록이 열립니다.':'청사진을 눌러 설계를 해금하면 선택 휠에서 해당 포탑을 고를 수 있고 업그레이드 목록이 열립니다.'));list.append(locked);
   if(selected===0){imageCommand='claim:rapid';text('image-action-label','청사진 클릭 · 기본 주문 무료 수령');$('image-action').disabled=busy;}
   else{const unlock=state.upgrades.find(c=>c.id==='unlock_'+selected);if(unlock){imageCommand='buy:'+unlock.id;text('image-action-label',unlock.canBuy?'청사진 클릭 · 재료로 해금':'잠금 · 해금 조건 미충족');$('image-action').disabled=!unlock.canBuy||busy;cards.push({...unlock,canBuy:false,reason:'왼쪽 청사진에서 해금'});}}
   $('image-action').hidden=false;
  }else cards=cards.filter(c=>!c.id.startsWith('unlock_'));
 }else if(tab==='global'){
  modelImage('Wrench','공학 스패너');text('stage-status',state.wrenchClaimed?"재지급 (5,000골드)":'정비 공구 수령 대기');$('image-action').hidden=false;$('image-action').disabled=!!state.wrenchClaimed||busy;imageCommand=state.wrenchClaimed?null:'claim:wrench';text('image-action-label',state.wrenchClaimed?'스패너 · 포탑 관리 지급 완료':'스패너 · 포탑 관리 수령');text('section-title','공용 포탑 강화');text('section-eyebrow','SHARED ENGINEERING');text('plate-code','TT · CORE');text('role','COMMON AUTOMATON SYSTEMS');text('model-name','공용 포탑 강화');text('model-description','설치 한도, 공용 지속시간과 공용 내구도를 개선합니다. 모든 포탑에 공통 적용됩니다.');text('unlock-badge','공용 투자');$('unlock-badge').classList.remove('locked');text('model-caption','룬 도선 · 수정 코어 · 정비 공구');
  stats.append(stat('동시 설치 한도',state.capacity,' / 3기'),stat('공용 기본 수명',number(state.baseLifetime),'초'),stat('공용 포탑 내구도','+'+number(state.sharedDurability.flat),'HP'),stat('공용 포탑 내구도','+'+number(state.sharedDurability.percent),'%'));
  text('scaling','시작: 1기 · 30초　｜　캐릭터 레벨당 1포인트 · 50포인트로 전체 투자 가능');cards=state.upgrades.filter(c=>c.group==='global');
 }else if(tab==='wrench'){
  modelImage('Wrench','공학 스패너');text('section-title','포탑 관리');text('section-eyebrow','TOWER MAINTENANCE');text('plate-code','TT · TOOL');text('role','ARCANE MAINTENANCE');text('model-name','포탑 관리');text('model-description','스패너 평타와 포탑 관리은 같은 강화량·지속시간을 사용합니다. 정비 시 수명을 갱신하고 내구도를 회복합니다.');text('unlock-badge','포탑 관리');text('model-caption','청동 공구 · 룬 도선 · 수정 코어');
  text('stage-status',state.wrenchClaimed?"재지급 (5,000골드)":'스패너 · 포탑 관리 수령 대기');$('image-action').hidden=false;$('image-action').disabled=state.wrenchClaimed||busy;imageCommand=state.wrenchClaimed?null:'claim:wrench';text('image-action-label',state.wrenchClaimed?'스패너 · 포탑 관리 지급 완료':'스패너 · 포탑 관리 수령');
  stats.append(stat('포탑 강화량','+'+number(state.wrench.amount),'%'),stat('포탑 강화 지속시간',number(state.wrench.duration),'초'),stat('포탑별 쿨다운','60','초'),stat('전체 강화 쿨다운','60','초'));
  text('scaling','정비 내구도 회복: '+number(state.repairPercent)+'% · 개별/전체 쿨다운은 독립');cards=state.upgrades.filter(c=>c.group==='maintenance');
 }else if(tab==='tactics'){
  modelImage('Rapid','전술 운용');text('section-title','전술');text('section-eyebrow','TACTICAL OPERATIONS');text('plate-code','TT · TACTICS');text('role','DETONATE · REDEPLOY · RECALL');text('model-name','전술 운용');text('model-description','전폭 범위, 재배치 복구, 회수 쿨타임을 강화합니다.');text('unlock-badge','전술 투자');$('unlock-badge').classList.remove('locked');text('model-caption','전폭 · 재배치 · 회수');
  const t=state.tactics||{blastRadius:300,redeployRepair:0,recallCooldown:20};stats.append(stat('전폭 폭발 반경',number(t.blastRadius),'units'),stat('재배치 회복',number(t.redeployRepair),'%'),stat('재배치 쿨타임','5','초'),stat('회수 쿨타임',number(t.recallCooldown),'초'));text('scaling','실제 회수 시에만 쿨타임 시작 · 초과 충전 지급 없음');cards=state.upgrades.filter(c=>c.group==='tactics');
 }else if(tab==='settings'){
  const options=state.settings||{language:'ko',damagePercent:100,durabilityPercent:100,durabilitySupported:false};
  modelImage('Wrench','설정');text('section-title','설정');text('section-eyebrow','WORKSHOP SETTINGS');text('plate-code','TT · CONFIG');text('role','WORKSHOP SETTINGS');text('model-name','작업대 설정');text('model-description','기본·시각 설정을 조절하고 HUD 설정에서 위치와 표시를 편집합니다. 변경한 설정은 게임 저장 시 보존됩니다.');text('unlock-badge','설정');text('model-caption','작업대 설정');text('scaling','피해량 배율은 숙련도·업그레이드·강화 계산에 추가 적용됩니다.');
  stats.append(stat('피해량 배율',options.damagePercent,'%'),stat('내구도 배율',options.durabilityPercent,'%'),stat('사거리 표시',options.rangeDisplay?'ON':'OFF',''),stat('설치 위치 미리보기',options.placementPreview===false?'OFF':'ON',''));
  function row(label,control,note){const box=elem('div','setting-row'),heading=elem('label','',label);if(control.id)heading.htmlFor=control.id;box.append(heading,control);if(note)box.append(elem('div','setting-note',note));list.append(box);return heading;}
  function settingSwitch(id,value,token){const group=elem('div','setting-segments');group.id=id;group.setAttribute('role','group');[false,true].forEach(on=>{const b=elem('button','',on?'ON':'OFF');b.dataset.value=on?'1':'0';b.setAttribute('aria-pressed',String(on===value));b.addEventListener('click',()=>{if(on!==value)command(token+(on?'1':'0'));});group.append(b)});return group;}
  if(settingsTab==='general'){
  function range(id,label,value,min,max,enabled,token,note){const input=elem('input');input.type='range';input.id=id;input.min=min;input.max=max;input.step=5;input.value=value;input.disabled=!enabled;const heading=row(label,input,note),output=elem('output','',value+'%');heading.append(output);input.addEventListener('input',()=>{output.textContent=input.value+'%';if(id==='setting-interface-volume')parent.postMessage({type:'tttd-interface-volume',value:Number(input.value)},location.origin)});input.addEventListener('change',()=>command(token+input.value));}
  range('setting-damage','포탑 피해량',options.damagePercent,25,500,true,'settings:damage:','기본값 100%');
  range('setting-durability','포탑 내구도',options.durabilityPercent,25,500,!!options.durabilitySupported,'settings:durability:','기본 내구도에 적용되는 배율입니다.');
  range('setting-interface-volume',"인터페이스 볼륨",options.interfaceVolume??80,0,100,true,'settings:interface_volume:',"음성과 효과음을 함께 조절합니다.");

  }else{
  const rangeToggle=settingSwitch('setting-range',!!options.rangeDisplay,'settings:range:');row('전체 포탑 사거리',rangeToggle,'청록색 최대 사거리 · 붉은색 박격포 최소 사거리 · 반투명 실선');
  const previewToggle=settingSwitch('setting-preview',options.placementPreview!==false,'settings:preview:');row('포탑 설치 위치 미리보기',previewToggle,'설치할 포탑의 위치 미리보기를 표시합니다.');

  const hologram=settingSwitch('setting-hologram',options.hologramDisplay!==false,'settings:hologram:');row('설치 청사진 홀로그램',hologram,'설치 주문을 꺼냈을 때 표시되는 청사진입니다. 설치 기능과 배치 파일은 유지됩니다.');

  }
 }
 if(navigationChanged)list.scrollTop=0;
 $('image-stage').classList.toggle('has-action',!$('image-action').hidden);cards.forEach(c=>list.append(cardNode(c)));if(!list.children.length)list.append(elem('div','empty','표시할 업그레이드가 없습니다.'));
 if((tab==='global'||tab==='wrench')&&state.wrenchClaimed){const badge=$('stage-status'),gold=state.materials.find(m=>m.id==='gold')?.count||0;badge.classList.add('resupply');badge.setAttribute('role','button');badge.tabIndex=0;badge.setAttribute('aria-disabled',String(busy||gold<5000));}
 window.TTTDPanelLayout?.setTab(tab);window.TTTDI18n?.apply(document.querySelector('.tablet'),state.settings?.language||'ko');
 if(tab==='global'||tab==='wrench')text('management-note','스패너 평타와 포탑 관리은 강화 효과를 갱신하며 쿨다운은 독립적으로 유지됩니다.');window.TTTDI18n?.apply(document.querySelector('.tablet'),state.settings?.language||'ko');
}
function resupply(){if(!state?.wrenchClaimed||!['global','wrench'].includes(tab)||busy||$('stage-status').getAttribute('aria-disabled')==='true')return;busy=true;command('resupply:wrench');if(!preview)setTimeout(()=>{busy=false;if(state)render()},900);}
$('stage-status').addEventListener('click',resupply);$('stage-status').addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();resupply();}});
$('model').addEventListener('click',()=>{if(imageCommand&&!$('image-action').disabled)$('image-action').click();});
$('image-action').addEventListener('click',()=>{if(busy||!imageCommand||$('image-action').disabled)return;busy=true;$('image-action').disabled=true;command(imageCommand);if(!preview)setTimeout(()=>{busy=false;if(state)render()},900)});
window.TTTDPanelUpdate=function(raw){try{const next=typeof raw==='string'?JSON.parse(raw):raw;if(!acceptsPanelPacket(next))return;if(!next||!Array.isArray(next.towers)||next.towers.length!==4||!next.points||!Array.isArray(next.upgrades))return;state=next;state.settings={...state.settings,language:window.TTTDInstalledLanguage||'ko'};busy=false;render();if(next.message)toast(next.message)}catch(e){text('connection','데이터 확인 필요')}};
window.TTTDPanelNotice=toast;
window.TTTDPanelNavigate=function(next,index){tab=next==='community'?'global':next;if(Number.isInteger(index))selected=Math.max(0,Math.min(3,index));render();};
document.querySelectorAll('.nav').forEach(n=>n.addEventListener('click',()=>{tab=n.dataset.tab==='community'?'global':n.dataset.tab;render()}));$('close').addEventListener('click',()=>command('close'));document.addEventListener('keydown',e=>{if((e.key==='Escape'||e.code==='Escape'||e.keyCode===27)){e.preventDefault();e.stopPropagation();command('close')}});
if(preview){const script=document.createElement('script');script.src='panel-preview.js';document.head.append(script)}else{let tries=0;const wait=setInterval(()=>{if(typeof window.tttdCommand==='function'){clearInterval(wait);command('refresh')}else if(++tries>=100){clearInterval(wait);text('connection','작업대 연결 확인 필요')}},100)}
})();





(()=>{let last=0;document.addEventListener('mouseover',e=>{if(e.target.closest('button')&&performance.now()-last>120){last=performance.now();parent.postMessage({type:'tttd-audio-fx',key:'hover'},location.origin)}},true)})();
