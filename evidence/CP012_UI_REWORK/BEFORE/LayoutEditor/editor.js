(function(){'use strict';
const $=id=>document.getElementById(id), frame=$('preview'), stage=$('stage'), overlay=$('overlay');
const definitions=[
 ['root','전체 패널','.tablet',{x:140,y:35,w:1320,h:830}],
 ['header','상단 제목·숙련도·포인트','.topbar',{x:0,y:0,w:1304,h:90}],
 ['navigation','왼쪽 메뉴','.sidebar',{x:0,y:90,w:158,h:656}],
 ['section','탭 제목','.section-title',{x:182,y:108,w:1098,h:48}],
 ['picker','포탑 선택 버튼','.tower-picker',{x:182,y:170,w:1098,h:42}],
 ['image','포탑·청사진 이미지','#image-stage',{x:182,y:228,w:690,h:274}],
 ['name','포탑 이름·해금 상태','.model-heading',{x:182,y:513,w:690,h:48}],
 ['description','포탑 설명','#model-description',{x:182,y:568,w:690,h:42}],
 ['stats','현재 성능 수치','#stats',{x:182,y:623,w:690,h:62}],
 ['scaling','숙련도 보정 설명','#scaling',{x:182,y:694,w:690,h:25}],
 ['management','스패너 조작 안내','#management-note',{x:182,y:724,w:690,h:21}],
 ['upgrades','업그레이드 목록','.upgrade-pane',{x:895,y:228,w:385,h:510}],
 ['footer','재료·설치 수량','.bottom-bar',{x:0,y:746,w:1304,h:68}]
];
const defMap=Object.fromEntries(definitions.map(d=>[d[0],d])),KEY='tttd-layout-editor-v1';
const clone=x=>JSON.parse(JSON.stringify(x));
function defaults(){return{format:'TTTD_LAYOUT',schemaVersion:1,editorVersion:'0.1.0',name:'내 TTTD 수정안',viewport:{width:1600,height:900},blocks:Object.fromEntries(definitions.map(([key,,selector,rect])=>[key,{...rect,visible:true}])),typography:{body:12,title:22,stat:23},imageZoom:100,notes:''};}
let state=defaults(),selected='root',scale=1,doc=null,edit=true,drag=null,history=[],future=[],saving=null,noticeTimer=0;
function notify(message){$('toast').textContent=message;$('toast').hidden=false;clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('toast').hidden=true,3400);}
function validate(raw){
 if(!raw||raw.format!=='TTTD_LAYOUT'||raw.schemaVersion!==1||!raw.blocks||!raw.viewport)throw Error('TTTD 레이아웃 JSON 형식이 아닙니다.');
 const result=defaults();
 const number=(n,min,max)=>{if(typeof n!=='number'||!Number.isFinite(n)||n<min||n>max)throw Error('좌표·크기 값이 허용 범위를 벗어났습니다.');return Math.round(n);};
 result.viewport={width:number(raw.viewport.width,640,7680),height:number(raw.viewport.height,480,4320)};
 for(const [key]of definitions){const block=raw.blocks[key];if(!block)throw Error('필수 영역 누락: '+key);result.blocks[key]={x:number(block.x,-7680,7680),y:number(block.y,-4320,4320),w:number(block.w,24,7680),h:number(block.h,18,4320),visible:key==='root'?true:block.visible!==false};}
 result.typography={body:number(raw.typography?.body??12,9,24),title:number(raw.typography?.title??22,14,36),stat:number(raw.typography?.stat??23,14,36)};
 result.imageZoom=number(raw.imageZoom??100,50,160);result.name=String(raw.name||'불러온 수정안').slice(0,80);result.notes=String(raw.notes||'').slice(0,3000);return result;
}
try{const saved=localStorage.getItem(KEY);if(saved)state=validate(JSON.parse(saved));}catch{ /* A corrupt or unavailable browser cache never prevents editing. */ }
function record(){history.push(clone(state));if(history.length>80)history.shift();future=[];buttons();}
function buttons(){$('undo').disabled=!history.length;$('redo').disabled=!future.length;}
function persist(){clearTimeout(saving);saving=setTimeout(()=>{try{localStorage.setItem(KEY,JSON.stringify(state));$('status').textContent='수정값 자동 저장됨 · 게임에는 적용되지 않음';}catch{$('status').textContent='브라우저 자동 저장 불가 · JSON 저장을 사용하세요.';}},250);}
function styles(layout){
 let css=`/* TTTD layout schema 1. Apply with the same panel DOM and container normalization. */\n`+
 `html,body{overflow:hidden!important}.tablet{display:block!important;transform:none!important;max-width:none!important;max-height:none!important}.work-area,.columns,.showcase{display:contents!important}.showcase{overflow:visible!important}\n`;
 for(const [key,,selector]of definitions){const b=layout.blocks[key];css+=`${selector}{position:absolute!important;left:${b.x}px!important;top:${b.y}px!important;width:${b.w}px!important;height:${b.h}px!important;min-height:0!important;min-width:0!important;margin:0!important;${!b.visible?'display:none!important;':''}}\n`;}
 css+=`.image-stage{padding:0 0 44px!important;overflow:hidden!important}.image-stage img{height:100%!important;width:100%!important;max-height:100%!important;margin:0!important;object-fit:contain!important;transform:scale(${layout.imageZoom/100})!important;transform-origin:center}.image-stage:not(.blueprint){padding-bottom:15px!important}.image-stage:not(.blueprint) .image-caption{bottom:4px!important}.image-action{padding-bottom:7px!important}.image-action>span{font-size:${layout.typography.body}px!important}.model-heading,.model-description,.scaling,.management-note{overflow:hidden!important}.upgrade-pane{display:flex;flex-direction:column;overflow:hidden}.upgrade-list{min-height:0;flex:1;overflow:auto}.bottom-bar{padding:8px 16px!important}.materials{gap:12px!important}\n`;
 const body=layout.typography.body,title=layout.typography.title;
 css+=`.model-description,.management-note,.scaling,.upgrade-card p,.locked-list,.nav,.upgrade-card .buy,.debug-action{font-size:${body}px!important}.topbar h1{font-size:${title}px!important}.section-title h2,.model-heading h3{font-size:${title}px!important}.upgrade-card h4,.pane-heading h3{font-size:${Math.round(body*1.15)}px!important}.stats strong{font-size:${layout.typography.stat}px!important}.requirement,.cost,.point-cost{font-size:${Math.max(9,body-1)}px!important}.stats>div>span{font-size:${Math.max(9,body-2)}px!important}\n`;
 return css;
}
function redraw(){if(!doc)return;
 let tag=doc.getElementById('tttd-layout-override');if(!tag){tag=doc.createElement('style');tag.id='tttd-layout-override';doc.head.append(tag);}tag.textContent=styles(state);
 const root=state.blocks.root;stage.style.width=state.viewport.width+'px';stage.style.height=state.viewport.height+'px';
 const backdrop=$('background').checked?'#18201c url("images/game-background.png") center/cover':'#16221d';
 stage.style.background=backdrop;doc.documentElement.style.setProperty('background',backdrop,'important');doc.body.style.setProperty('background','transparent','important');
 renderOverlay();warnings();persist();
}
function rect(key){const root=state.blocks.root,b=state.blocks[key];return{x:b.x+(key==='root'?0:root.x+8),y:b.y+(key==='root'?0:root.y+8),w:b.w,h:b.h};}
function actualShown(key){const b=state.blocks[key];if(!b.visible)return false;const node=doc?.querySelector(defMap[key][2]);return !!node&&frame.contentWindow.getComputedStyle(node).display!=='none';}
function renderOverlay(){overlay.textContent='';
 for(const [key,name]of definitions){if(!actualShown(key))continue;const r=rect(key),box=document.createElement('div');box.dataset.key=key;box.className='box'+(key==='root'?' root':'')+(key===selected?' active':'');Object.assign(box.style,{left:r.x+'px',top:r.y+'px',width:r.w+'px',height:r.h+'px'});
 const label=document.createElement('span');label.className='box-label';label.textContent=name;box.append(label);const handle=document.createElement('span');handle.className='resize';handle.dataset.resize='true';box.append(handle);overlay.append(box);}
 overlay.classList.toggle('no-grid',!$('grid').checked);if(!$('grid').checked)overlay.querySelectorAll('.box:not(.active)').forEach(b=>b.style.borderColor='transparent');
 document.querySelectorAll('[data-layer]').forEach(b=>{b.classList.toggle('active',b.dataset.layer===selected);b.classList.toggle('off',!state.blocks[b.dataset.layer].visible);});
}
function warnings(){
 const problems=[],root=state.blocks.root,vp=state.viewport;
 if(root.x<0||root.y<0||root.x+root.w>vp.width||root.y+root.h>vp.height)problems.push('전체 패널이 화면 밖으로 나감');
 for(const [key,name]of definitions.slice(1)){const b=state.blocks[key];if(!actualShown(key))continue;if(b.x<0||b.y<0||b.x+b.w>root.w-16||b.y+b.h>root.h-16)problems.push(name+' 영역이 패널 밖');}
 const node=doc?.querySelector('.upgrade-list');if(node&&node.clientHeight<85&&node.children.length)problems.push('업그레이드 목록 높이 부족');
 $('overflow-status').textContent=problems.length?problems.slice(0,2).join(' · '):'패널·영역 경계 정상';
}
function fit(){const wrap=$('stage-wrap');scale=Math.min((wrap.clientWidth-28)/state.viewport.width,(wrap.clientHeight-28)/state.viewport.height);scale=Math.max(.08,scale);stage.style.transform=`scale(${scale})`;stage.style.left=(wrap.clientWidth-state.viewport.width*scale)/2+'px';stage.style.top=(wrap.clientHeight-state.viewport.height*scale)/2+'px';$('scale-label').textContent=`${state.viewport.width} × ${state.viewport.height} · 화면 맞춤 ${Math.round(scale*100)}%`;}
function controls(){const b=state.blocks[selected];$('selection-name').textContent=defMap[selected][1];for(const k of ['x','y','w','h'])$(k).value=b[k];$('visible').checked=b.visible;$('visible').disabled=selected==='root';$('coordinate-note').textContent=selected==='root'?'좌표 기준: 화면 왼쪽 위':'좌표 기준: 패널 테두리 안쪽 왼쪽 위';$('image-zoom').value=state.imageZoom;$('zoom-value').textContent=state.imageZoom+'%';$('body-font').value=state.typography.body;$('title-font').value=state.typography.title;$('stat-font').value=state.typography.stat;$('layout-name').value=state.name;$('notes').value=state.notes;
 const value=state.viewport.width+','+state.viewport.height;if(![...$('resolution').options].some(o=>o.value===value)){const o=document.createElement('option');o.value=value;o.textContent=state.viewport.width+' × '+state.viewport.height+' · 불러온 크기';$('resolution').append(o);}$('resolution').value=value;buttons();}
function select(key){selected=key;controls();renderOverlay();}
function apply(){controls();redraw();fit();}
function saveBlob(name,text,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
function filename(){return(state.name||'TTTD-layout').replace(/[<>:"/\\|?*\u0000-\u001f]/g,'_').slice(0,70);}
function undo(){if(!history.length)return;future.push(clone(state));state=history.pop();apply();}
function redo(){if(!future.length)return;history.push(clone(state));state=future.pop();apply();}
for(const [key,name]of definitions){const b=document.createElement('button');b.type='button';b.dataset.layer=key;b.textContent=name;b.addEventListener('click',()=>select(key));$('layers').append(b);}
for(const k of ['x','y','w','h'])$(k).addEventListener('input',()=>{const value=Number($(k).value),minimum=k==='w'?24:k==='h'?18:-7680,maximum=k==='h'?4320:7680;if($(k).value.trim()===''||!Number.isFinite(value)||value<minimum||value>maximum)return;record();state.blocks[selected][k]=Math.round(value);apply();});
$('visible').addEventListener('change',()=>{record();state.blocks[selected].visible=$('visible').checked;redraw();});
for(const [id,key]of [['body-font','body'],['title-font','title'],['stat-font','stat']])$(id).addEventListener('input',()=>{const n=Number($(id).value);if(n<Number($(id).min)||n>Number($(id).max)||!Number.isFinite(n))return;record();state.typography[key]=Math.round(n);apply();});
$('image-zoom').addEventListener('input',()=>{record();state.imageZoom=Number($('image-zoom').value);apply();});
$('layout-name').addEventListener('input',()=>{record();state.name=$('layout-name').value;persist();});$('notes').addEventListener('input',()=>{record();state.notes=$('notes').value;persist();});
$('resolution').addEventListener('change',()=>{record();const [w,h]=$('resolution').value.split(',').map(Number);state.viewport={width:w,height:h};state.blocks.root.x=Math.round((w-state.blocks.root.w)/2);state.blocks.root.y=Math.round((h-state.blocks.root.h)/2);apply();});
$('center-root').addEventListener('click',()=>{record();const b=state.blocks.root;b.x=Math.round((state.viewport.width-b.w)/2);b.y=Math.round((state.viewport.height-b.h)/2);apply();});
$('reset-block').addEventListener('click',()=>{record();state.blocks[selected]=clone(defaults().blocks[selected]);apply();});
$('reset-all').addEventListener('click',()=>{record();state=defaults();apply();notify('기본 배치로 초기화했습니다. 실행 취소로 복구할 수 있습니다.');});
$('undo').addEventListener('click',undo);$('redo').addEventListener('click',redo);$('fit').addEventListener('click',fit);
for(const id of ['background','grid'])$(id).addEventListener('input',redraw);
$('mode').addEventListener('click',()=>{edit=!edit;$('mode').textContent=edit?'편집 중':'버튼 미리보기 중';$('mode').setAttribute('aria-pressed',String(edit));overlay.classList.toggle('preview-mode',!edit);$('status').textContent=edit?'영역을 끌어 배치를 조절하세요.':'패널 버튼을 직접 눌러 볼 수 있습니다. 실제 게임 상태는 바뀌지 않습니다.';});
function showTab(){if(!doc)return;const button=doc.querySelector(`[data-tab="${$('tab').value}"]`);button?.click();if($('tab').value==='towers')doc.querySelectorAll('.tower-choice')[Number($('tower').value)]?.click();requestAnimationFrame(()=>{redraw();controls();});}
$('tab').addEventListener('change',showTab);$('tower').addEventListener('change',()=>{$('tab').value='towers';showTab();});
$('fixture').addEventListener('change',()=>{frame.contentWindow.TTTDEditorFixture?.($('fixture').value);showTab();});
$('download').addEventListener('click',()=>{const result={...clone(state),savedAt:new Date().toISOString(),review:{tab:$('tab').value,tower:Number($('tower').value),fixture:$('fixture').value}};saveBlob(filename()+'.json',JSON.stringify(result,null,2),'application/json');notify('수정안 JSON을 저장했습니다. 이 파일을 채팅에 첨부해 주세요.');});
$('css-download').addEventListener('click',()=>saveBlob(filename()+'.css',styles(state),'text/css'));
$('import-button').addEventListener('click',()=>$('import-file').click());$('import-file').addEventListener('change',async()=>{const file=$('import-file').files?.[0];if(!file)return;try{if(file.size>500000)throw Error('수정안 JSON이 너무 큽니다.');const loaded=validate(JSON.parse(await file.text()));record();state=loaded;apply();notify('수정안을 불러왔습니다.');}catch(error){notify('불러오기 실패: '+error.message);}finally{$('import-file').value='';}});
overlay.addEventListener('pointerdown',event=>{if(!edit||event.button!==0)return;const box=event.target.closest('[data-key]');if(!box)return;event.preventDefault();select(box.dataset.key);record();drag={key:selected,resize:!!event.target.closest('[data-resize]'),startX:event.clientX,startY:event.clientY,base:clone(state.blocks[selected]),pointer:event.pointerId};overlay.setPointerCapture(event.pointerId);overlay.focus();});
overlay.addEventListener('pointermove',event=>{if(!drag)return;const snap=n=>$('snap').checked?Math.round(n/8)*8:Math.round(n),dx=(event.clientX-drag.startX)/scale,dy=(event.clientY-drag.startY)/scale,b=state.blocks[drag.key];if(drag.resize){b.w=Math.max(24,Math.min(7680,snap(drag.base.w+dx)));b.h=Math.max(18,Math.min(4320,snap(drag.base.h+dy)));}else{b.x=snap(drag.base.x+dx);b.y=snap(drag.base.y+dy);}controls();redraw();});
function endDrag(event){if(!drag)return;try{overlay.releasePointerCapture(drag.pointer);}catch{}drag=null;controls();redraw();}
overlay.addEventListener('pointerup',endDrag);overlay.addEventListener('pointercancel',endDrag);
document.addEventListener('keydown',event=>{if(/^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName))return;if(event.ctrlKey||event.metaKey){if(event.key.toLowerCase()==='z'){event.preventDefault();event.shiftKey?redo():undo();}else if(event.key.toLowerCase()==='y'){event.preventDefault();redo();}return;}if(!edit||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key))return;event.preventDefault();record();const b=state.blocks[selected],d=event.shiftKey?10:1;b.x+=event.key==='ArrowLeft'?-d:event.key==='ArrowRight'?d:0;b.y+=event.key==='ArrowUp'?-d:event.key==='ArrowDown'?d:0;apply();});
frame.addEventListener('load',()=>{doc=frame.contentDocument;if(!doc?.querySelector('.tablet'))return;doc.addEventListener('click',()=>requestAnimationFrame(()=>{renderOverlay();warnings();}));apply();showTab();$('status').textContent='실제 패널 기반 편집 준비 완료 · 게임 파일 변경 없음';});
new ResizeObserver(fit).observe($('stage-wrap'));frame.srcdoc=window.TTTD_LAYOUT_SOURCE;controls();fit();
})();
