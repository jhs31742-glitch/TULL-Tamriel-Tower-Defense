/* Native Skyrim SNDR playback only. Epoch and panel session reject stale callbacks. */
(()=>{'use strict';let epoch=-1,sequence=-1,session='',enabled=true,lastClick=0,welcomeTimer=0,voiceFallback=0;const seen=new Set();
function send(key){if(!enabled||!session||typeof window.tttdAudio!=='function')return false;window.tttdAudio(session+':'+key);return true;}
function stop(){send('drag_end');enabled=false;seen.clear();clearTimeout(welcomeTimer);clearTimeout(voiceFallback)}
function click(){if(performance.now()-lastClick<45)return;lastClick=performance.now();send('switch_f')}
function welcome(){if(document.querySelector('.play-scene')?.dataset.phase!=='complete')return;window.TTTDRequestWelcome?.()}
function phase(id){if(!enabled||!session||seen.has(id))return;seen.add(id);send('drag_end');const map={startup:['power_on','initializing'],recognition:['recognition_link'],auth:['authenticated_fx','authenticated'],boot:['boot_industrial'],complete:['online_fx','online'],welcome:['welcome'],loading:['transition_link','connecting'],open:['ui_open']};for(const key of map[id]||[])send(key);if(id==='complete')welcomeTimer=setTimeout(welcome,4500);if(id==='welcome')voiceFallback=setTimeout(()=>window.TTTDTypeWelcome?.(),1500)}
function packet(p){const e=p?.epoch,s=p?.sequence;if(!Number.isSafeInteger(e)||!Number.isSafeInteger(s)||e<epoch||e===epoch&&s<=sequence)return false;const next=e+':'+(p.panelSession||0);if(next!==session){clearTimeout(welcomeTimer);clearTimeout(voiceFallback);session=next;enabled=true;seen.clear();if(p.relicBootRequired)phase('startup')}epoch=e;sequence=s;return true}
window.TTTDAudioEvent=raw=>{let p;try{p=typeof raw==='string'?JSON.parse(raw):raw}catch{return}if(!enabled||p.session!==session)return;if(p.key==='online'&&!p.started){clearTimeout(welcomeTimer);welcomeTimer=setTimeout(welcome,600)}if(p.key==='welcome'&&p.started){clearTimeout(voiceFallback);window.TTTDTypeWelcome?.()}};
window.TTTDSystemAudio={phase,packet,click,send,stop,wake(){},get state(){return {backend:'SkyrimSoundDescriptors',session,enabled}}};window.TTTDAudioStop=stop;
document.addEventListener('click',e=>{if(e.target.closest('button,[role="button"]'))click()},true);
let dragging=false,lastProgress=0;const end=()=>{if(dragging)send('drag_end');dragging=false};
document.addEventListener('pointerdown',e=>{if(e.target.closest('.unlock-handle')&&document.querySelector('.play-scene')?.dataset.phase==='ready'){dragging=true;send('drag_start')}},true);
document.addEventListener('pointermove',()=>{if(!dragging||performance.now()-lastProgress<45)return;lastProgress=performance.now();const h=document.querySelector('.unlock-handle'),rail=document.querySelector('.unlock-rail');const max=rail.clientWidth-h.offsetWidth-6;const x=new DOMMatrix(getComputedStyle(h).transform).m41;send('drag:'+Math.max(0,Math.min(100,Math.round(100*x/Math.max(1,max)))))},true);
for(const event of ['pointerup','pointercancel','lostpointercapture','blur'])window.addEventListener(event,end,true);
window.addEventListener('message',e=>{if(e.source!==document.querySelector('.production-ui')?.contentWindow||e.origin!==location.origin)return;if(e.data?.type==='tttd-audio-click')click();if(e.data?.type==='tttd-interface-volume'&&Number.isFinite(e.data.value))send('volume:'+Math.round(Math.max(0,Math.min(100,e.data.value))));if(e.data?.type==='tttd-audio-fx'&&['select_d','navigate','hover'].includes(e.data.key))send(e.data.key)});
window.addEventListener('pagehide',stop);
})();
