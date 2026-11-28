(function(){'use strict';
const $=id=>document.getElementById(id), frame=$('preview'), stage=$('stage'), overlay=$('overlay');
const core=window.TTTDLayoutCore;
const definitions=core.blocks.map(([key,name,selector])=>[key,name,selector,core.normalize(window.TTTD_LAYOUT_PRESETS[TTTD_LAYOUT_PRESETS.length-1]).blocks[key]]);
const defMap=Object.fromEntries(definitions.map(d=>[d[0],d])),KEY='tttd-layout-editor-v4-cp014';
const clone=x=>JSON.parse(JSON.stringify(x));
function defaults(){return core.normalize(window.TTTD_LAYOUT_PRESETS[TTTD_LAYOUT_PRESETS.length-1]);}
function currentMenu(){return $('tab').value==='community'?'global':$('tab').value;}
function blocks(){return core.effective(state,currentMenu());}

let state=defaults(),selected='root',scale=1,doc=null,edit=true,drag=null,history=[],future=[],saving=null,noticeTimer=0,snapGuides=[];
function notify(message){$('toast').textContent=message;$('toast').hidden=false;clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('toast').hidden=true,3400);}
function validate(raw){return core.normalize(raw);}

try{const saved=localStorage.getItem(KEY);if(saved)state=validate(JSON.parse(saved));}catch{ /* A corrupt or unavailable browser cache never prevents editing. */ }
function record(){history.push(clone(state));if(history.length>80)history.shift();future=[];buttons();}
function buttons(){$('undo').disabled=!history.length;$('redo').disabled=!future.length;}
function persist(){clearTimeout(saving);saving=setTimeout(()=>{try{localStorage.setItem(KEY,JSON.stringify(state));$('status').textContent='수정값 자동 저장됨 · 게임에는 적용되지 않음';}catch{$('status').textContent='브라우저 자동 저장 불가 · JSON 저장을 사용하세요.';}},250);}
function styles(layout){return core.css(layout,currentMenu());}

function redraw(){if(!doc)return;
 let tag=doc.getElementById('tttd-layout-override');if(!tag){tag=doc.createElement('style');tag.id='tttd-layout-override';doc.head.append(tag);}tag.textContent=styles(state);
 const root=blocks().root;stage.style.width=state.viewport.width+'px';stage.style.height=state.viewport.height+'px';
 const backdrop=$('background').checked?'#18201c url("images/game-background.png") center/cover':'#16221d';
 stage.style.background=backdrop;doc.documentElement.style.setProperty('background',backdrop,'important');doc.body.style.setProperty('background','transparent','important');
 renderOverlay();warnings();persist();
}
function rect(key){const root=blocks().root,b=blocks()[key],local=/^stat[0-3]$/.test(key)?blocks().stats:{x:0,y:0};return{x:b.x+local.x+(key==='root'?0:root.x+8),y:b.y+local.y+(key==='root'?0:root.y+8),w:b.w,h:b.h};}
function actualShown(key){if(/^stat[0-3]$/.test(key)&&!state.individualStats)return false;const b=blocks()[key];if(!b.visible)return false;const node=doc?.querySelector(defMap[key][2]);return !!node&&frame.contentWindow.getComputedStyle(node).display!=='none';}
function renderOverlay(){layers();overlay.textContent='';
 for(const [key,name]of definitions){if(!actualShown(key))continue;const r=rect(key),box=document.createElement('div');box.dataset.key=key;box.className='box'+(key==='root'?' root':'')+(key===selected?' active':'');Object.assign(box.style,{left:r.x+'px',top:r.y+'px',width:r.w+'px',height:r.h+'px',zIndex:key===selected?100000:2000+blocks()[key].z});
 const label=document.createElement('span');label.className='box-label';label.textContent=name;box.append(label);const handle=document.createElement('span');handle.className='resize';handle.dataset.resize='true';box.append(handle);overlay.append(box);}
 for(const guide of snapGuides){const line=document.createElement('i'),root=blocks().root,local=/^stat[0-3]$/.test(selected)?blocks().stats:{x:0,y:0};line.className='magnetic-guide '+guide.axis;Object.assign(line.style,guide.axis==='x'?{left:(root.x+8+local.x+guide.value)+'px',top:(root.y+8)+'px',height:(root.h-16)+'px'}:{left:(root.x+8)+'px',top:(root.y+8+local.y+guide.value)+'px',width:(root.w-16)+'px'});overlay.append(line);}
 overlay.classList.toggle('no-grid',!$('grid').checked);if(!$('grid').checked)overlay.querySelectorAll('.box:not(.active)').forEach(b=>b.style.borderColor='transparent');
 document.querySelectorAll('[data-layer]').forEach(b=>{b.classList.toggle('active',b.dataset.layer===selected);b.classList.toggle('off',!blocks()[b.dataset.layer].visible);});
}
function warnings(){
 const problems=[],root=blocks().root,vp=state.viewport;
 if(root.x<0||root.y<0||root.x+root.w>vp.width||root.y+root.h>vp.height)problems.push('전체 패널이 화면 밖으로 나감');
 for(const [key,name]of definitions.slice(1)){const b=blocks()[key];if(!actualShown(key))continue;if(b.x<0||b.y<0||b.x+b.w>(/^stat[0-3]$/.test(key)?blocks().stats.w:root.w-16)||b.y+b.h>(/^stat[0-3]$/.test(key)?blocks().stats.h:root.h-16))problems.push(name+' 영역이 패널 밖');}
 const node=doc?.querySelector('.upgrade-list');if(node&&node.clientHeight<85&&node.children.length)problems.push('업그레이드 목록 높이 부족');
 $('overflow-status').textContent=problems.length?problems.slice(0,2).join(' · '):'패널·영역 경계 정상';
}
function fit(){const wrap=$('stage-wrap');scale=Math.min((wrap.clientWidth-28)/state.viewport.width,(wrap.clientHeight-28)/state.viewport.height);scale=Math.max(.08,scale);stage.style.transform=`scale(${scale})`;stage.style.left=(wrap.clientWidth-state.viewport.width*scale)/2+'px';stage.style.top=(wrap.clientHeight-state.viewport.height*scale)/2+'px';$('scale-label').textContent=`${state.viewport.width} × ${state.viewport.height} · 화면 맞춤 ${Math.round(scale*100)}%`;}
function controls(){const b=blocks()[selected];$('selection-name').textContent=defMap[selected][1];for(const k of ['x','y','w','h','z'])$(k).value=b[k];$('visible').checked=b.visible;$('visible').disabled=selected==='root';$('coordinate-note').textContent=selected==='root'?'좌표 기준: 화면 왼쪽 위':/^stat[0-3]$/.test(selected)?'좌표 기준: 현재 성능 수치 영역 안쪽':'좌표 기준: 패널 테두리 안쪽 왼쪽 위';$('image-zoom').value=state.imageZoom;$('zoom-value').textContent=state.imageZoom+'%';$('body-font').value=state.typography.body;$('title-font').value=state.typography.title;$('stat-font').value=state.typography.stat;$('layout-name').value=state.name;$('notes').value=state.notes;$('magnet').checked=state.editorOptions.magnet;$('magnet-gap').value=state.editorOptions.magnetGap;$('magnet-distance').value=state.editorOptions.magnetDistance;$('individual-stats').checked=state.individualStats;$('scope').checked=!!state.menuLayouts[currentMenu()];$('stats-columns').value=state.statsColumns;$('font-size').value=state.fontSizes[$('font-group').value];
 const value=state.viewport.width+','+state.viewport.height;if(![...$('resolution').options].some(o=>o.value===value)){const o=document.createElement('option');o.value=value;o.textContent=state.viewport.width+' × '+state.viewport.height+' · 불러온 크기';$('resolution').append(o);}$('resolution').value=value;buttons();}
function select(key){selected=key;if(/^stat[0-3]$/.test(key)&&!state.individualStats){record();state.individualStats=true;redraw();}const toast=doc?.getElementById('toast');if(toast&&key==='toast'){toast.textContent='투자 결과 알림 · 위치 편집 미리보기';toast.classList.add('visible');toast.dataset.layoutDemo='1';}else if(toast?.dataset.layoutDemo){toast.classList.remove('visible');delete toast.dataset.layoutDemo;}controls();renderOverlay();}
function apply(){controls();redraw();fit();}
function saveBlob(name,text,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
function filename(){return(state.name||'TTTD-layout').replace(/[<>:"/\\|?*\u0000-\u001f]/g,'_').slice(0,70);}
function undo(){if(!history.length)return;future.push(clone(state));state=history.pop();apply();}
function redo(){if(!future.length)return;history.push(clone(state));state=future.pop();apply();}
function layers(){const keys=[...definitions].sort((a,b)=>blocks()[b[0]].z-blocks()[a[0]].z);$('layers').textContent='';for(const [key,name]of keys){const b=document.createElement('button');b.type='button';b.dataset.layer=key;b.textContent=name+' · '+blocks()[key].z;b.addEventListener('click',()=>select(key));$('layers').append(b);}}
layers();
for(const k of ['x','y','w','h','z'])$(k).addEventListener('input',()=>{const value=Number($(k).value),minimum=k==='w'?24:k==='h'?18:k==='z'?-100:-7680,maximum=k==='h'?4320:k==='z'?1000:7680;if($(k).value.trim()===''||!Number.isFinite(value)||value<minimum||value>maximum)return;record();blocks()[selected][k]=Math.round(value);apply();});
$('visible').addEventListener('change',()=>{record();blocks()[selected].visible=$('visible').checked;redraw();});
for(const [id,key]of [['body-font','body'],['title-font','title'],['stat-font','stat']])$(id).addEventListener('input',()=>{const n=Number($(id).value);if(n<Number($(id).min)||n>Number($(id).max)||!Number.isFinite(n))return;record();state.typography[key]=Math.round(n);for(const group of key==='title'?['topTitle','sectionTitle','modelTitle']:key==='stat'?['statValue']:['description','nav','upgradeDescription','upgradeButton'])state.fontSizes[group]=Math.round(n);apply();});
$('image-zoom').addEventListener('input',()=>{record();state.imageZoom=Number($('image-zoom').value);apply();});
$('layout-name').addEventListener('input',()=>{record();state.name=$('layout-name').value;persist();});$('notes').addEventListener('input',()=>{record();state.notes=$('notes').value;persist();});
$('resolution').addEventListener('change',()=>{record();const [w,h]=$('resolution').value.split(',').map(Number);state.viewport={width:w,height:h};blocks().root.x=Math.round((w-blocks().root.w)/2);blocks().root.y=Math.round((h-blocks().root.h)/2);apply();});
$('center-root').addEventListener('click',()=>{record();const b=blocks().root;b.x=Math.round((state.viewport.width-b.w)/2);b.y=Math.round((state.viewport.height-b.h)/2);apply();});
$('reset-block').addEventListener('click',()=>{record();blocks()[selected]=clone(core.normalize(window.TTTD_LAYOUT_PRESETS[Number($('preset').value)]).blocks[selected]);apply();});
$('reset-all').addEventListener('click',()=>{record();state=defaults();apply();notify('기본 배치로 초기화했습니다. 실행 취소로 복구할 수 있습니다.');});
$('undo').addEventListener('click',undo);$('redo').addEventListener('click',redo);$('fit').addEventListener('click',fit);
for(const id of ['background','grid'])$(id).addEventListener('input',redraw);
$('mode').addEventListener('click',()=>{edit=!edit;$('mode').textContent=edit?'편집 중':'버튼 미리보기 중';$('mode').setAttribute('aria-pressed',String(edit));overlay.classList.toggle('preview-mode',!edit);$('status').textContent=edit?'영역을 끌어 배치를 조절하세요.':'패널 버튼을 직접 눌러 볼 수 있습니다. 실제 게임 상태는 바뀌지 않습니다.';});
function showTab(){if(!doc)return;frame.contentWindow.TTTDPanelNavigate?.(currentMenu(),Number($('tower').value));requestAnimationFrame(()=>{redraw();controls();});}
$('tab').addEventListener('change',showTab);$('tower').addEventListener('change',()=>{$('tab').value='towers';showTab();});
$('fixture').addEventListener('change',()=>{frame.contentWindow.TTTDEditorFixture?.($('fixture').value);showTab();});
$('download').addEventListener('click',()=>{const result={...clone(state),savedAt:new Date().toISOString(),review:{tab:$('tab').value,tower:Number($('tower').value),fixture:$('fixture').value}};saveBlob(filename()+'.json',JSON.stringify(result,null,2),'application/json');notify('수정안 JSON을 저장했습니다. 이 파일을 채팅에 첨부해 주세요.');});
$('css-download').addEventListener('click',()=>saveBlob(filename()+'.css',styles(state),'text/css'));
$('import-button').addEventListener('click',()=>$('import-file').click());$('import-file').addEventListener('change',async()=>{const file=$('import-file').files?.[0];if(!file)return;try{if(file.size>500000)throw Error('수정안 JSON이 너무 큽니다.');const loaded=validate(JSON.parse(await file.text()));record();state=loaded;apply();notify('수정안을 불러왔습니다.');}catch(error){notify('불러오기 실패: '+error.message);}finally{$('import-file').value='';}});
overlay.addEventListener('pointerdown',event=>{if(!edit||event.button!==0)return;const box=event.target.closest('[data-key]');if(!box)return;event.preventDefault();select(box.dataset.key);record();drag={key:selected,resize:!!event.target.closest('[data-resize]'),startX:event.clientX,startY:event.clientY,base:clone(blocks()[selected]),pointer:event.pointerId};overlay.setPointerCapture(event.pointerId);overlay.focus();});
overlay.addEventListener('pointermove',event=>{if(!drag)return;const snap=n=>$('snap').checked?Math.round(n/8)*8:Math.round(n),dx=(event.clientX-drag.startX)/scale,dy=(event.clientY-drag.startY)/scale,b=blocks()[drag.key];if(drag.resize){b.w=Math.max(24,Math.min(7680,snap(drag.base.w+dx)));b.h=Math.max(18,Math.min(4320,snap(drag.base.h+dy)));}else{b.x=snap(drag.base.x+dx);b.y=snap(drag.base.y+dy);}snapGuides=[];if(state.editorOptions.magnet&&!event.altKey){const result=core.magnet(blocks(),drag.key,b,state.editorOptions.magnetDistance,state.editorOptions.magnetGap,drag.resize,definitions.map(d=>d[0]).filter(actualShown));for(const k of ['x','y','w','h'])b[k]=result[k];snapGuides=result.guides;}controls();redraw();});
function endDrag(event){if(!drag)return;try{overlay.releasePointerCapture(drag.pointer);}catch{}drag=null;snapGuides=[];controls();redraw();}
overlay.addEventListener('pointerup',endDrag);overlay.addEventListener('pointercancel',endDrag);
document.addEventListener('keydown',event=>{if(/^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName))return;if(event.ctrlKey||event.metaKey){if(event.key.toLowerCase()==='z'){event.preventDefault();event.shiftKey?redo():undo();}else if(event.key.toLowerCase()==='y'){event.preventDefault();redo();}return;}if(!edit||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key))return;event.preventDefault();record();const b=blocks()[selected],d=event.shiftKey?10:1;b.x+=event.key==='ArrowLeft'?-d:event.key==='ArrowRight'?d:0;b.y+=event.key==='ArrowUp'?-d:event.key==='ArrowDown'?d:0;apply();});
for(const [key,label]of core.fonts){const o=document.createElement('option');o.value=key;o.textContent=label;$('font-group').append(o);}
$('font-group').addEventListener('change',()=>{$('font-size').value=state.fontSizes[$('font-group').value];});
$('font-size').addEventListener('input',()=>{const n=Number($('font-size').value);if(!$('font-size').value||!Number.isFinite(n)||n<8||n>64)return;record();state.fontSizes[$('font-group').value]=Math.round(n);redraw();});
$('magnet').addEventListener('change',()=>{record();state.editorOptions.magnet=$('magnet').checked;persist();});
for(const [id,key,min]of [['magnet-gap','magnetGap',0],['magnet-distance','magnetDistance',1]])$(id).addEventListener('input',()=>{const n=Number($(id).value);if(!$(id).value||!Number.isFinite(n)||n<min||n>64)return;record();state.editorOptions[key]=Math.round(n);persist();});
$('individual-stats').addEventListener('change',()=>{record();state.individualStats=$('individual-stats').checked;apply();});
$('stats-columns').addEventListener('change',()=>{record();state.statsColumns=Number($('stats-columns').value);apply();});
$('scope').addEventListener('change',()=>{record();if($('scope').checked)state.menuLayouts[currentMenu()]=clone(state.blocks);else delete state.menuLayouts[currentMenu()];apply();});
$('preset').addEventListener('change',()=>{record();state=core.normalize(window.TTTD_LAYOUT_PRESETS[Number($('preset').value)]);apply();notify('사용자 수정안 프리셋을 불러왔습니다.');});
for(const [id,delta]of [['layer-up',1],['layer-down',-1]])$(id).addEventListener('click',()=>{record();blocks()[selected].z=Math.max(-100,Math.min(1000,blocks()[selected].z+delta));apply();});
frame.addEventListener('load',()=>{doc=frame.contentDocument;if(!doc?.querySelector('.tablet'))return;doc.addEventListener('click',()=>requestAnimationFrame(()=>{const section=doc.querySelector('.work-area')?.dataset.section;if(section&&[...$('tab').options].some(o=>o.value===section))$('tab').value=section;redraw();controls();}));apply();showTab();$('status').textContent='실제 패널 기반 편집 준비 완료 · 게임 파일 변경 없음';});
new ResizeObserver(fit).observe($('stage-wrap'));frame.srcdoc=window.TTTD_LAYOUT_SOURCE;controls();fit();
})();
