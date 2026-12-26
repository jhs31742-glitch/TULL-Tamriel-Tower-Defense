/* SF appearance text only. Actual material/perk names and purchase logic are preserved. */
(()=>{'use strict';document.documentElement.dataset.tttdTheme='sf-red';
const substitutions=[['드웨머 공학 작업대','전술 공학 작업대'],['Dwemer Engineering Workshop','Tactical Engineering Workshop'],['드웨머 마도공학','전술 시스템 공학'],['청동 공구','전술 정비 공구'],['룬 도선','전력 회로'],['수정 코어','에너지 코어'],['마력 회로 연결','시스템 연결'],['드웨머풍','기계식'],['Dwarven arcane engineering','Tactical systems engineering']];
function text(value){let out=value;for(const [from,to]of substitutions)out=out.split(from).join(to);if(out.trim()==='Dwemer')out=out.replace('Dwemer','Mechanical');return out;}
function apply(){const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while((n=walk.nextNode())){if(['SCRIPT','STYLE'].includes(n.parentElement?.tagName))continue;const changed=text(n.nodeValue);if(changed!==n.nodeValue)n.nodeValue=changed;}}
if(window.TTTDI18n){const original=TTTDI18n.apply;TTTDI18n.apply=function(root,lang){original(root,lang);const title=root.querySelector('.brand h1'),value=lang==='en'?'Tactical Engineering Workshop':'전술 공학 작업대';if(title&&title.textContent!==value)title.textContent=value;apply();};}
let queued=false;new MutationObserver(()=>{if(queued)return;queued=true;queueMicrotask(()=>{queued=false;apply();});}).observe(document.body,{subtree:true,childList:true,characterData:true});apply();
})();
