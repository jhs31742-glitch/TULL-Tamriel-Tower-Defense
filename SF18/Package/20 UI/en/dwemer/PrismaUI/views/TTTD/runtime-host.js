/* Live Prisma bridge. No demo economy, fabricated snapshots or preview fallback. */
(()=>{'use strict';
const root=document.getElementById('relic-first-boot'),frame=root.querySelector('.production-ui');
let latest=null,initialized=false,lastBootRequired=false,lastSession='';
const native=token=>{if(typeof window.tttdCommand==='function')window.tttdCommand(token)};
let exFrame=null,exSelected=false,closedSession='';
function suspendEX(){
 closedSession=lastSession;
 if(exFrame)exitEX(true)
}

window.addEventListener('DOMContentLoaded',()=>{const original=window.TTTDAudioStop;window.TTTDAudioStop=(...args)=>{suspendEX();original?.(...args)}});
function exitEX(remember=false){if(!remember)exSelected=false;if(exFrame){native('ex:stop');let d=frame.contentDocument;d.getElementById('exNav')?.classList.remove('active');let prev=d.querySelector('.nav[data-exprev]');if(prev){prev.classList.add('active');prev.removeAttribute('data-exprev')}d.querySelector('.work-area')?.classList.remove('ex-live');exFrame.remove()}exFrame=null;frame.contentWindow.focus()}
function syncEX(){
 const side=frame.contentDocument?.querySelector('[data-tab="community"]');
 if(!side||!latest)return;
 let bt=frame.contentDocument.getElementById('exNav');
 if(!bt){bt=side.ownerDocument.createElement('button');bt.id='exNav';bt.className='nav';const mark=side.ownerDocument.createElement('span');mark.textContent='EX';mark.style.cssText='font:bold 21px/1 Georgia;letter-spacing:1px';bt.append(mark,side.ownerDocument.createTextNode(''));side.after(bt);
 const style=side.ownerDocument.createElement('style');style.textContent='.work-area.ex-live{display:block!important;position:absolute!important;left:158px!important;top:90px!important;width:1162px!important;height:672px!important;z-index:20;padding:0!important}.work-area.ex-live> :not(iframe){visibility:hidden!important}.tablet:has(.ex-live) .nav.active:not(#exNav){background:none;box-shadow:none;border-color:transparent}';side.ownerDocument.head.appendChild(style);
 side.ownerDocument.addEventListener('click',e=>{if(e.target.closest('.nav:not(#exNav)')&&exSelected)exitEX()},true);
 bt.onclick=()=>{if(!exSelected){exSelected=true;syncEX()}}
 }
 if(!latest.exAccess||latest.relicBootRequired){exSelected=false;if(exFrame)exitEX()}
 if(exFrame&&!exFrame.isConnected){exFrame=null}
 if(exSelected&&closedSession!==lastSession&&!exFrame){
  const d=side.ownerDocument,area=d.querySelector('.work-area')
  if(!area)return
  const prev=d.querySelector('.nav.active:not(#exNav)')
  if(prev){prev.setAttribute('data-exprev','1');prev.classList.remove('active')}
  bt.classList.add('active');area.classList.add('ex-live')
  const child=d.createElement('iframe');exFrame=child
  child.style.cssText='position:absolute;left:0;top:0;width:100%;height:100%;z-index:200;border:0;background:transparent'
  child.src='ex/index.html';child.onload=()=>{if(exFrame===child){syncEX();child.focus()}}
  area.appendChild(child)
 }
 const caption=Number(latest.exMask)===262143?'Explore & Recover':'Special Design';
 if(bt.lastChild.nodeValue!==caption){bt.lastChild.nodeValue=caption;bt.setAttribute('aria-label','EX '+caption)}
 bt.disabled=!latest.exAccess;bt.title=bt.disabled?'Spend 50 growth points first':caption;bt.style.opacity=bt.disabled?'.45':'1';
 if(!latest.exAccess&&exFrame)exitEX();
 if(exFrame)exFrame.contentWindow.postMessage({type:'ex-state',mask:latest.exMask,gold:latest.exGold,cargo:latest.cargo},'*')
}
window.addEventListener('message',e=>{
 if(!exFrame||e.source!==exFrame.contentWindow)return;
 if(latest?.exMask===262143){
  if(['ex:claim','ex:deep','ex:surface'].includes(e.data)){native(e.data);return}
  const cue=new Map([['vault-open','navigate'],['vault-close','select_d'],['vault-hover','hover'],['vault-click','switch_f']]).get(e.data)
  if(cue){window.TTTDSystemAudio?.send(cue);return}
 }
 if(e.data==='ex-music'&&latest.exMask===262143)native('ex:music');else if(e.data==='ex-stop')native('ex:stop');else if(e.data==='ex-ready')syncEX();else if(e.data==='ex-exit')exitEX();
 else if(Number.isInteger(e.data)&&e.data>=0&&e.data<18&&latest?.exAccess)native('ex:'+e.data)
});
window.addEventListener('keydown',e=>{if(exFrame&&e.key==='Escape'){e.stopImmediatePropagation();if(exFrame.contentDocument?.querySelector('#popup[open]'))exFrame.contentWindow.closeHold();else exitEX()}},true);
function forward(){syncEX();if(latest&&typeof frame.contentWindow?.TTTDPanelUpdate==='function')frame.contentWindow.TTTDPanelUpdate(latest)}
window.TTTDPanelUpdate=raw=>{
 try{
  const packet=typeof raw==='string'?JSON.parse(raw):raw;
  if(!packet||!Array.isArray(packet.towers)||packet.towers.length!==4)return;
  if(window.TTTDSystemAudio&&!window.TTTDSystemAudio.packet(packet))return;
  latest=packet;
  const required=packet.relicBootRequired===true;
  const session=String(packet.epoch)+':'+String(packet.panelSession||0);
  if(!initialized||session!==lastSession||required&&!lastBootRequired){window.TTTDRelicSetBoot(required);initialized=true;document.body.classList.add('runtime-ready')}
  if(session!==lastSession){
   if(exFrame)exitEX(true)
   if(lastSession&&lastSession.split(':')[0]!==String(packet.epoch))exSelected=false
   lastSession=session;closedSession=''
  }
  lastBootRequired=required;forward();
 }catch(error){console.error('TTTD_RUNTIME_PACKET',error)}
};
window.addEventListener('message',event=>{
 if(event.source!==frame.contentWindow)return;
 if(event.data?.type==='tttd-runtime-command'&&typeof event.data.token==='string')native(event.data.token);
 if(event.data?.type==='tttd-runtime-ready'){forward();if(root.relicDemo?.phase==='open')frame.contentWindow.postMessage({type:'ui-reveal'},'*');native('refresh')}
});
window.addEventListener('tttd-relic-boot-finished',()=>native('boot:complete'));
window.addEventListener('keydown',event=>{
 if(event.key==='Escape'){event.preventDefault();native('close')}

});
let attempts=0;const timer=setInterval(()=>{if(typeof window.tttdCommand==='function'){clearInterval(timer);native('refresh')}else if(++attempts>=150){clearInterval(timer);console.error('TTTD_RUNTIME_BRIDGE unavailable')}},100);
})();
