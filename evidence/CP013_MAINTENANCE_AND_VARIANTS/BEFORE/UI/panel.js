(function(){'use strict';
const $=id=>document.getElementById(id),params=new URLSearchParams(location.search),preview=params.get('preview')==='1';
let state=null,tab=params.get('tab')||'towers',selected=Math.max(0,Math.min(3,Number(params.get('tower'))||0)),noticeTimer=0,busy=false;
const types=[{key:'Rapid',name:'연사형 포탑',role:'STANDARD AUTOMATON',desc:'회전식 세 총열을 사용하는 기본형. 지속적인 사격으로 접근하는 적을 저지합니다.'},{key:'Heavy',name:'대구경형 포탑',role:'HEAVY CALIBER AUTOMATON',desc:'느린 연사 속도와 높은 단발 피해. 총구 배출구와 반동 기구를 갖춘 대구경 설계입니다.'},{key:'LongRange',name:'장거리형 포탑',role:'ARCANE PRECISION AUTOMATON',desc:'각인된 다각형 포신과 수정 집속 아치. 긴 사거리에서 정밀하게 적을 제압합니다.'},{key:'Howitzer',name:'박격포형 포탑',role:'ARCANE MORTAR AUTOMATON',desc:'높은 발사각을 유지하며 곡선으로 날아가 폭발하는 화염구를 발사합니다.'}];
function elem(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}
function text(id,value){$(id).textContent=value}
function number(value,digits){return Number.isFinite(Number(value))?Number(value).toFixed(digits||0):'—'}
function toast(message){clearTimeout(noticeTimer);text('toast',message);$('toast').classList.add('visible');noticeTimer=setTimeout(()=>$('toast').classList.remove('visible'),3000)}
function command(token){
 if(preview&&window.tttdPreviewAction){window.tttdPreviewAction(token);return}
 if(typeof window.tttdCommand==='function'){window.tttdCommand(token);return}
 toast('작업대 연결을 기다리는 중입니다.');
}
function buy(card,button){if(busy||!card.canBuy)return;busy=true;button.disabled=true;button.classList.add('busy');command(card.command||('buy:'+card.id));setTimeout(()=>{busy=false;if(state)render()},900)}
const tooltip=document.createElement('aside');tooltip.className='upgrade-tooltip';tooltip.id='upgrade-tooltip';tooltip.hidden=true;tooltip.setAttribute('role','tooltip');document.body.append(tooltip);
let tooltipHideTimer,tooltipAnchor;function hideTooltip(){clearTimeout(tooltipHideTimer);tooltip.hidden=true;}
function deferHideTooltip(){if(document.activeElement===tooltipAnchor)return;clearTimeout(tooltipHideTimer);tooltipHideTimer=setTimeout(hideTooltip,140);}
tooltip.addEventListener('mouseenter',()=>clearTimeout(tooltipHideTimer));tooltip.addEventListener('mouseleave',hideTooltip);window.addEventListener('resize',hideTooltip);document.addEventListener('keydown',event=>{if(event.key==='Escape')hideTooltip();});
function showTooltip(card,button){
 tooltipAnchor=button;
 tooltip.textContent='';tooltip.append(elem('h4','',card.label));const capped=card.max&&card.rank>=card.max;
 if(capped)tooltip.append(elem('div','','최대 단계'));
 else{const req=elem('div','requirements');(card.requirements||[]).forEach(r=>req.append(elem('div',r.met?'good':'bad',(r.met?'✓ ':'◇ ')+r.label)));tooltip.append(req);const costs=elem('div','costs');if(card.points)costs.append(elem('div',state.points.available>=card.points?'good':'bad','성장 포인트 '+state.points.available+' / '+card.points));(card.cost||[]).forEach(c=>costs.append(elem('div',c.have>=c.need?'good':'bad',c.name+' '+c.have+' / '+c.need)));tooltip.append(costs);if(!card.points&&!(card.cost||[]).length)tooltip.append(elem('div','','추가 재료 없음'));}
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
function cardNode(card){
 const box=elem('article','upgrade-card'),heading=elem('h4');heading.append(elem('span','',card.label),elem('span','rank',card.max?'('+number(card.rank)+' / '+number(card.max)+')':''));box.append(heading,elem('p','',card.description||''));
 const button=elem('button','buy',card.canBuy?(card.cta||'강화하기'):(card.max&&card.rank>=card.max?'최대 단계':'조건 확인'));button.setAttribute('aria-disabled',String(!card.canBuy||busy));button.setAttribute('aria-describedby','upgrade-tooltip');button.addEventListener('click',()=>buy(card,button));button.addEventListener('mouseenter',()=>showTooltip(card,button));button.addEventListener('focus',()=>showTooltip(card,button));button.addEventListener('mouseleave',deferHideTooltip);button.addEventListener('blur',hideTooltip);box.append(button);return box;
}
function stat(label,value,unit){const n=elem('div','stat');n.append(elem('span','',label));const v=elem('strong','',value);n.append(v);if(unit)n.append(elem('small','',unit));return n}
let imageCommand=null;
function modelImage(key,alt,blueprint=false){const image=$('model');image.classList.toggle('wrench',key==='Wrench');const asset=key+(blueprint?'_Blueprint.svg':'.png');$('image-stage').classList.toggle('blueprint',blueprint);if(image.dataset.key!==asset){image.dataset.key=asset;image.src='images/'+asset+'?v=0.4.2';image.alt=alt+(blueprint?' 미해금 청사진':'')}image.onload=()=>image.style.visibility='visible';image.onerror=()=>image.style.visibility='hidden';}
function render(){
 if(!state)return;
 text('smith',number(state.skills.smithing));text('enchant',number(state.skills.enchanting));text('sum',number(state.skills.smithing+state.skills.enchanting));text('player-level','캐릭터 Lv. '+number(state.playerLevel));text('points-left',number(state.points.available));text('points-ledger','사용 '+number(state.points.spent)+' / 획득 '+number(state.points.earned)+' · 상한 50');
 text('connection',preview?'미리보기 · 샘플 데이터':'작업대 연결됨');$('preview-tag').hidden=!preview;
 hideTooltip();
 const devButton=document.querySelector('[data-tab="debug"]');devButton.hidden=!state.dev;if(tab==='debug'&&!state.dev)tab='settings';
 document.querySelectorAll('.nav').forEach(n=>n.classList.toggle('active',n.dataset.tab===((tab==='global'||tab==='wrench')?'community':tab)));document.querySelector('.work-area').dataset.section=tab;
 const picker=$('tower-picker');picker.textContent='';picker.hidden=tab==='settings'||tab==='debug';
 if(tab==='global'||tab==='wrench'){[['global','공용 강화'],['wrench','장비·능력']].forEach(([id,label])=>{const button=elem('button','tower-choice'+(tab===id?' active':''),label);button.addEventListener('click',()=>{tab=id;render();});picker.append(button);});}
 else if(tab==='towers')state.towers.forEach((tower,i)=>{const b=elem('button','tower-choice'+(i===selected?' active':'')+(tower.unlocked?'':' locked'));b.append(elem('small','',String(i+1).padStart(2,'0')),elem('span','',types[i].name.replace(' 포탑','')));b.addEventListener('click',()=>{selected=i;render()});picker.append(b)});
 const materials=$('materials');materials.textContent='';state.materials.forEach(m=>{const n=elem('div','material material-'+m.id);n.append(elem('i','ingot'),elem('span','',m.name),elem('b','',number(m.count)));materials.append(n)});
 text('active-summary','설치 포탑 '+state.active.length+' / '+state.capacity);
 const stats=$('stats'),list=$('upgrades');stats.textContent='';list.textContent='';imageCommand=null;$('image-action').hidden=true;text('stage-status','');
 let cards=[];
 if(tab==='towers'){
  const t=state.towers[selected],meta=types[selected];modelImage(meta.key,meta.name,!t.unlocked);text('stage-status',t.unlocked?'해금 완료':'잠긴 설계');text('section-title','포탑 설계');text('section-eyebrow','AUTOMATON SCHEMATICS');text('plate-code','TT · '+String(selected+1).padStart(2,'0'));text('role',meta.role);text('model-name',meta.name);text('model-description',meta.desc);text('unlock-badge',t.unlocked?'사용 가능한 설계':'해금 필요');$('unlock-badge').classList.toggle('locked',!t.unlocked);text('upgrade-title','포탑별 업그레이드');text('upgrade-hint','선택한 종류에만 추가 적용');text('model-caption','드웨머 마도공학 · '+meta.name);
  stats.append(stat('현재 피해량',number(t.damage,1),' / 발'),stat('연사 속도',number(t.rate,1),'발/초'),stat('기준 대비 사거리',number(t.rangePct),'%'),stat('설치 지속시간',number(t.lifetime),'초'));
  text('scaling','피해 보정: 기본 피해 × [1 + (제련 '+number(state.skills.smithing)+' + 마법부여 '+number(state.skills.enchanting)+') / 100] · 적 저항 적용 전');
  cards=state.upgrades.filter(c=>c.group==='tower'&&c.kind===selected);
  if(!t.unlocked){
   cards=[];const locked=elem('div','locked-list');locked.append(elem('strong','',selected===0?'기본 설계 수령 대기':'미해금 포탑 설계'),elem('p','',selected===0?'청사진을 누르면 연사형 설치 주문을 무료로 1회 받고 업그레이드 목록이 열립니다.':'청사진을 눌러 설계를 해금하면 설치 주문을 받고 해당 포탑의 업그레이드 목록이 열립니다.'));list.append(locked);
   if(selected===0){imageCommand='claim:rapid';text('image-action-label','청사진 클릭 · 기본 주문 무료 수령');$('image-action').disabled=busy;}
   else{const unlock=state.upgrades.find(c=>c.id==='unlock_'+selected);if(unlock){imageCommand='buy:'+unlock.id;text('image-action-label',unlock.canBuy?'청사진 클릭 · 포인트·재료로 해금':'잠금 · 해금 조건 미충족');$('image-action').disabled=!unlock.canBuy||busy;cards.push({...unlock,canBuy:false,reason:'왼쪽 청사진에서 해금'});}}
   $('image-action').hidden=false;text('upgrade-title','설계 해금 전 · 강화 잠금');
  }else cards=cards.filter(c=>!c.id.startsWith('unlock_'));
 }else if(tab==='global'){
  modelImage('Wrench','공학 스패너');text('stage-status',state.wrenchClaimed?'1회 지급 완료':'정비 공구 수령 대기');$('image-action').hidden=false;$('image-action').disabled=!!state.wrenchClaimed||busy;imageCommand=state.wrenchClaimed?null:'claim:wrench';text('image-action-label',state.wrenchClaimed?'스패너 지급 완료':'스패너 이미지 클릭 · 무료 1회 지급');text('section-title','공용 업그레이드');text('section-eyebrow','SHARED ENGINEERING');text('plate-code','TT · CORE');text('role','COMMON AUTOMATON SYSTEMS');text('model-name','공학 스패너 · 공용 강화');text('model-description','설치 한도와 수명, 스패너·전체 강화 능력을 개선합니다. 모든 포탑에 공통 적용됩니다.');text('unlock-badge','공용 투자');$('unlock-badge').classList.remove('locked');text('upgrade-title','공용 업그레이드');text('upgrade-hint','포탑 전체 · 관리 능력에 적용');text('model-caption','룬 도선 · 수정 코어 · 정비 공구');
  stats.append(stat('동시 설치 한도',state.capacity,' / 3기'),stat('공용 기본 수명',number(state.baseLifetime),'초'),stat('스패너 강화량','+'+number(state.wrench.amount),'%'),stat('전체 강화량','+'+number(state.power.amount),'%'));
  text('scaling','시작: 1기 · 30초　｜　캐릭터 레벨당 1포인트, 최대 50포인트');cards=state.upgrades.filter(c=>c.group==='global');
 }else if(tab==='wrench'){
  modelImage('Wrench','공학 스패너');text('section-title','장비·능력');text('section-eyebrow','ENGINEERING TOOLS');text('plate-code','TT · TOOL');text('role','ARCANE MAINTENANCE WRENCH');text('model-name','공학 스패너');text('model-description','평타로 맞힌 첫 포탑의 수명을 갱신하고 강화합니다. 강타는 그 포탑을 철거합니다. 전체 강화 능력과 서로 덮어쓸 수 있습니다.');text('unlock-badge','한손 정비 도구');text('upgrade-title','장비와 능력');text('upgrade-hint','강화 투자는 공용 업그레이드');text('model-caption','청동 공구 · 룬 도선 · 수정 코어');
  stats.append(stat('스패너 피해 강화','+'+number(state.wrench.amount),'%'),stat('스패너 강화 지속',number(state.wrench.duration),'초'),stat('포탑별 쿨다운','60','초'),stat('전체 강화 쿨다운','60','초'));
  text('scaling','스패너와 전체 강화의 쿨다운은 독립 · 강화는 중첩 없이 새 효과로 갱신');cards=[{id:'tool_info',label:'스패너 1회 수령',description:state.wrenchClaimed?'이 캐릭터는 스패너 지급을 완료했습니다.':'공용 강화 탭에서 스패너 이미지를 누르면 무료로 1회 지급됩니다.',canBuy:false,reason:state.wrenchClaimed?'지급 완료':'공용 강화 탭에서 수령',cost:[],requirements:[]}];
  cards.push({id:'info',label:'전체 강화 능력',description:state.power.unlocked?'Z 능력에 전장 강화를 장착하면 모든 포탑의 수명과 강화 효과를 갱신합니다. 남은 쿨다운 '+number(state.power.remaining)+'초.':'공용 업그레이드에서 전장 강화 능력을 해금할 수 있습니다.',canBuy:false,reason:state.power.unlocked?'습득 완료':'공용 업그레이드에서 해금',cost:[],requirements:[]});
 }else if(tab==='settings'){
  const options=state.settings||{language:'ko',damagePercent:100,durabilityPercent:100,durabilitySupported:false,developerAvailable:state.dev,developer:state.dev};
  modelImage('Wrench','설정');text('section-title','설정');text('section-eyebrow','WORKSHOP SETTINGS');text('plate-code','TT · CONFIG');text('role','WORKSHOP SETTINGS');text('model-name','작업대 설정');text('model-description','언어, 포탑 피해량과 DEV 표시를 조절합니다. 변경한 설정은 저장됩니다.');text('unlock-badge','설정');text('upgrade-title','설정');text('upgrade-hint','변경 즉시 적용');text('model-caption','작업대 설정');text('scaling','피해량 배율은 숙련도·업그레이드·강화 계산에 추가 적용됩니다.');
  stats.append(stat('피해량 배율',options.damagePercent,'%'),stat('내구도 배율',options.durabilityPercent,'%'),stat('DEV',options.developer?'ON':'OFF',''),stat('언어',options.language==='en'?'EN':'KO',''));
  function row(label,control,note){const box=elem('div','setting-row'),heading=elem('label','',label);if(control.id)heading.htmlFor=control.id;box.append(heading,control);if(note)box.append(elem('div','setting-note',note));list.append(box);return heading;}
  const language=elem('select');language.id='setting-language';for(const [value,label]of [['ko','한국어'],['en','English']]){const o=elem('option','',label);o.value=value;language.append(o);}language.value=options.language;language.addEventListener('change',()=>command('settings:language:'+language.value));row('언어',language);
  function range(id,label,value,min,max,enabled,token,note){const input=elem('input');input.type='range';input.id=id;input.min=min;input.max=max;input.step=5;input.value=value;input.disabled=!enabled;const heading=row(label,input,note),output=elem('output','',value+'%');heading.append(output);input.addEventListener('input',()=>output.textContent=input.value+'%');input.addEventListener('change',()=>command(token+input.value));}
  range('setting-damage','포탑 피해량',options.damagePercent,25,500,true,'settings:damage:','기본값 100%');
  range('setting-durability','포탑 내구도',options.durabilityPercent,25,500,!!options.durabilitySupported,'settings:durability:','포탑 체력 시스템 연결 후 사용할 수 있습니다.');
  const dev=elem('button','',options.developer?'DEV ON':'DEV OFF');dev.id='setting-dev';dev.disabled=!options.developerAvailable;dev.setAttribute('aria-pressed',String(!!options.developer));dev.addEventListener('click',()=>command('settings:dev:'+(options.developer?'0':'1')));row('DEV',dev,options.developerAvailable?'메뉴 표시와 개발자 명령 사용을 함께 전환합니다.':'배포 빌드에서는 DEV 기능을 사용할 수 없습니다.');
 }else if(tab==='debug'){
  modelImage('Rapid','개발 진단');text('section-title','개발자 모드');text('section-eyebrow','DEVELOPER WORKBENCH');text('plate-code','TT · DEV');text('role','DEVELOPMENT BUILD ONLY');text('model-name','시험·진단 도구');text('model-description','재료 소비, 주문 해금, 강화 갱신과 포탑 교체를 시험합니다. 배포 빌드에서는 이 탭과 디버그 명령을 비활성화합니다.');text('unlock-badge','DEV 전용');text('upgrade-title','디버그 기능');text('upgrade-hint','개발 후보에서만 실행');text('model-caption','게임 실행 결과와 브라우저 시안을 구분');stats.append(stat('설치 포탑',state.active.length,'기'),stat('설치 한도',state.capacity,'기'),stat('잔여 성장 포인트',state.points.available,'P'),stat('성장 포인트 상한','50','P'));text('scaling',state.runtime||'');
  list.append(elem('div','dev-warning','재료 지급은 인벤토리에 반영됩니다. 일반 업그레이드는 실제 요구 조건·포인트·재료를 검사합니다.'));
  const box=elem('div','debug-actions');[['debug:kit','코어 테스트 키트 · 4종 주문/스패너/강화/설치 3기'],['debug:materials','시험 재료 100개씩 일괄 지급'],['debug:spells','포탑 주문 4종 시험 지급'],['debug:cooldowns','강화 효과 · 쿨다운 초기화'],['debug:recall','설치 포탑 전부 회수'],['refresh','상태 다시 확인']].forEach(([token,label])=>{const b=elem('button','debug-action',label);b.addEventListener('click',()=>command(token));box.append(b)});list.append(box);
  list.append(elem('pre','debug-status',(state.runtime||'')+'\n'+state.active.map((a,i)=>'#'+(i+1)+' '+(a.name||types[a.kind||0].name)+' · '+number(a.remaining)+'s · 스패너 '+number(a.wrenchCooldown)+'s · 강화 '+number(a.buffRemaining||0)+'s / +'+number(a.buffBonus||0)+'%').join('\n')));
 }
 $('image-stage').classList.toggle('has-action',!$('image-action').hidden);cards.forEach(c=>list.append(cardNode(c)));if(!list.children.length)list.append(elem('div','empty','표시할 업그레이드가 없습니다.'));
 window.TTTDPanelLayout?.setTab(tab);window.TTTDI18n?.apply(document.querySelector('.tablet'),state.settings?.language||'ko');
 text('management-note',tab==='towers'?'스패너 평타: 수명 갱신 · 강화　/　강타: 맞힌 첫 포탑 철거':'강화 효과는 새 효과로 덮어쓰며, 스패너·전체 강화의 쿨다운은 독립적으로 유지됩니다.');window.TTTDI18n?.apply(document.querySelector('.tablet'),state.settings?.language||'ko');
}
$('image-action').addEventListener('click',()=>{if(busy||!imageCommand||$('image-action').disabled)return;busy=true;$('image-action').disabled=true;command(imageCommand);setTimeout(()=>{busy=false;if(state)render()},900)});
window.TTTDPanelUpdate=function(raw){try{const next=typeof raw==='string'?JSON.parse(raw):raw;if(!next||!Array.isArray(next.towers)||next.towers.length!==4||!next.points||!Array.isArray(next.upgrades))return;state=next;busy=false;render();if(next.message)toast(next.message)}catch(e){text('connection','데이터 확인 필요')}};
window.TTTDPanelNotice=toast;
window.TTTDPanelNavigate=function(next,index){tab=next==='community'?'global':next;if(Number.isInteger(index))selected=Math.max(0,Math.min(3,index));render();};
document.querySelectorAll('.nav').forEach(n=>n.addEventListener('click',()=>{tab=n.dataset.tab==='community'?'global':n.dataset.tab;render()}));$('close').addEventListener('click',()=>command('close'));document.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();command('close')}});
if(preview){const script=document.createElement('script');script.src='panel-preview.js';document.head.append(script)}else{let tries=0;const wait=setInterval(()=>{if(typeof window.tttdCommand==='function'){clearInterval(wait);command('refresh')}else if(++tries>=100){clearInterval(wait);text('connection','작업대 연결 확인 필요')}},100)}
})();
