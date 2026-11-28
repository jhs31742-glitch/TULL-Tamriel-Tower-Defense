(()=>{'use strict';
const F=FormationEditor,A=TTTDHologramAdapter,$=id=>document.getElementById(id);
const box=document.createElement('section');box.id='holo-adjust';
box.innerHTML=`<div class="holo-line"><strong>시점별 위치·크기 조절</strong><button id="holo-view-fp">1인칭</button><button id="holo-view-tp">3인칭</button><button id="holo-installed">현재 설치본 프리셋</button><span id="holo-summary"></span></div><div class="holo-line" id="holo-sliders"></div><div class="holo-line"><label>판 가로 <input id="holo-width" type="number" min="4" max="200" step="1"></label><label>판 세로 <input id="holo-height" type="number" min="4" max="200" step="1"></label><button id="holo-connect">게임 배치 파일 연결</button><button id="holo-save-linked" disabled>연결 파일에 저장</button><span id="holo-file-status" role="status">연결하거나 JSON을 저장해 게임용 파일에 덮어쓰세요.</span></div>`;
document.querySelector('.tttd-hologram-toolbar').after(box);
const style=document.createElement('style');style.textContent='#holo-adjust{padding:10px 16px;background:#102b30;border-bottom:1px solid #5a8c91}.holo-line{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:5px 0}.holo-line input[type=number]{width:80px}.holo-line label{display:flex;align-items:center;gap:5px}.holo-line input[type=range]{width:155px}.holo-line button[aria-pressed=true]{background:#31616b;border-color:#8ee6e2}#holo-summary,#holo-file-status{font-size:12px;color:#b5dfd6}';document.head.append(style);
for(const [key,label,min,max,step] of [['x','좌우 X',-160,160,1],['y','앞뒤 Y',0,200,1],['z','높이 Z',0,200,1],['scale','전체 크기',.05,2,.01]]){
 const labelEl=document.createElement('label');labelEl.innerHTML=`${label} <input id="holo-${key}" type="range" min="${min}" max="${max}" step="${step}"><output id="holo-value-${key}"></output>`;$('holo-sliders').append(labelEl);
 const el=$('holo-'+key),target=$('slide-'+key);
 for(const event of ['pointerdown','input','change'])el.addEventListener(event,()=>{target.value=el.value;target.dispatchEvent(event==='pointerdown'?new PointerEvent(event):new Event(event,{bubbles:true}));sync();});
}
function project(){const lib=F.getLibrary();return lib.spells.find(s=>s.id==='tttd-installation')?.project;}
function sync(){const p=project();if(!p||!A.variants.includes(p.activeFormation))return;const v=A.panel(p,p.activeFormation),first=p.activeFormation==='firstPerson';
 $('holo-view-fp').setAttribute('aria-pressed',String(first));$('holo-view-tp').setAttribute('aria-pressed',String(!first));
 for(const [key,value] of [['x',v.position[0]],['y',v.position[1]],['z',v.position[2]],['scale',v.scale]]){const el=$('holo-'+key);el.min=Math.min(Number(el.min),value);el.max=Math.max(Number(el.max),value);el.value=value;$('holo-value-'+key).textContent=Number(value).toFixed(key==='scale'?2:0);}
 if(document.activeElement!==$('holo-width'))$('holo-width').value=v.size[0];if(document.activeElement!==$('holo-height'))$('holo-height').value=v.size[2];$('holo-summary').textContent=`${first?'1인칭':'3인칭'} · 실제 크기 ${(v.size[0]*v.scale).toFixed(1)} × ${(v.size[2]*v.scale).toFixed(1)} 유닛 · 캐릭터 발 기준`;
}
function selectView(key){const lib=F.getLibrary(),p=lib.spells.find(s=>s.id==='tttd-installation')?.project;if(!p)return;p.activeFormation=key;F.replace(lib);F.select([A.panel(p,key).id]);F.fit();sync();}
for(const [id,key] of [['fp','firstPerson'],['tp','thirdPerson']])$('holo-view-'+id).onclick=()=>selectView(key);
for(const [id,target] of [['width','sx'],['height','sz']])$('holo-'+id).onchange=()=>{const el=$('holo-'+id),value=Number(el.value);if(!Number.isFinite(value)||value<4||value>200){sync();return;}$(target).value=value;$(target).dispatchEvent(new Event('change',{bubbles:true}));sync();};
function installed(){TTTDHologramEditor.importLayout(TTTDInstalledLayout);sync();$('holo-file-status').textContent='현재 설치본 프리셋을 불러왔습니다. 게임 파일은 변경하지 않았습니다.';}
$('holo-installed').onclick=installed;
let handle=null,lastText='';const status=text=>$('holo-file-status').textContent=text;
$('holo-connect').onclick=async()=>{try{
 if(!window.showOpenFilePicker){status('이 브라우저는 파일 연결을 지원하지 않습니다. 상단 JSON 저장 후 게임용 파일에 덮어쓰세요.');return;}
 const [chosen]=await window.showOpenFilePicker({multiple:false,types:[{description:'TTTD 배치 JSON',accept:{'application/json':['.json']}}]});
 const file=await chosen.getFile();if(file.size>1024*1024)throw Error('배치 파일은 1MiB 이하만 지원합니다.');const text=await file.text();const data=JSON.parse(text);A.validateLayout(data);
 TTTDHologramEditor.importLayout(data);handle=chosen;lastText=text;$('holo-save-linked').disabled=false;sync();status('연결: '+chosen.name+' · 수정 후 연결 파일에 저장을 누르세요.');
 }catch(e){if(e.name!=='AbortError')status('연결 실패: '+e.message);}};
$('holo-save-linked').onclick=async()=>{if(!handle)return;try{
 const current=await (await handle.getFile()).text();if(current!==lastText)throw Error('파일이 외부에서 변경되었습니다. 다시 연결해 최신 배치를 읽으세요.');
 const layout=A.exportLayout(F.getLibrary()),text=JSON.stringify(layout,null,2);A.validateLayout(layout);const writer=await handle.createWritable();try{await writer.write(text);await writer.close();}catch(e){await writer.abort().catch(()=>{});throw e;}
 const actual=await (await handle.getFile()).text();if(actual!==text)throw Error('저장 후 파일 내용이 일치하지 않습니다.');lastText=text;status('저장 완료 · 게임은 약 1초 후 배치 파일을 다시 읽습니다.');
 }catch(e){status('저장 실패: '+e.message);}};
for(const event of ['input','change','click'])document.addEventListener(event,()=>requestAnimationFrame(sync));
globalThis.TTTDHologramAdjust={selectView,sync,installed};sync();
})();
