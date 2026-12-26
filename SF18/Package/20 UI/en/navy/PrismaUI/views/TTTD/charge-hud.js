(()=>{'use strict';
const root=document.createElement('div');root.id='tttd-mini-review';root.hidden=true;root.innerHTML="<div class=\"hud\" aria-label=\"Tower charges\"></div>";document.body.append(root);
const hud=root.firstElementChild,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),names=["Rapid","Flame","Long range","Mortar"],colors=['#b2df72','#ed985d','#8dd5f4','#d8c46a'],order=[0,1,3,2],maximum=[5,2,2,2],cooldown=[18,67.5,67.5,60];
const turretGlyphs=["M5 32h26 M10 29h17 M14 24v5 M8 14h13v10H8z M21 14h14v4H21 M21 20h14v4H21 M5 18h3 M11 11h7v3", "M5 32h26 M13 25v5 M6 14h16v11H6z M10 8h6v6 M22 17h13v6H22 M24 14h7 M7 8h2v6 M18 8h2v6", "M3 32h29 M8 24h11v6H8z M7 17h14v7H7z M21 18h16v3H21 M23 15h11 M10 13h8v4 M32 16v7", "M6 33h25 M11 26h15v5H11z M13 25L24 8l8 5-11 17 M22 9l4-5 9 6-4 5 M15 19l9 6 M11 24l-4-3-3 5 7 4"];
let state=null,key='',nodes=new Map(),layout={x:5000,y:9100,scale:100,opacity:100,style:1,show:true,vertical:false};
function fit(){hud.classList.toggle("vertical",!!layout.vertical);const w=innerWidth,h=innerHeight,scale=Math.min(h/1080*layout.scale/100,(w-24)/(hud.offsetWidth+12)),hw=hud.offsetWidth*scale/2+6,hh=hud.offsetHeight*scale/2+6,x=clamp(w*layout.x/10000,hw,w-hw),y=clamp(h*layout.y/10000,hh,h-hh);hud.style.left=x+'px';hud.style.top=y+'px';hud.style.transform=`translate(-50%,-50%) scale(${scale})`;layout.x=Math.round(x/w*10000);layout.y=Math.round(y/h*10000);hud.style.opacity=layout.opacity/100;}
function applyLayout(input){const before=JSON.stringify(layout);if(input){for(const [k,min,max]of [['x',0,10000],['y',0,10000],['scale',50,200],['opacity',20,100],['style',0,1]])if(Number.isFinite(input[k]))layout[k]=clamp(input[k],min,max);if(typeof input.vertical==='boolean')layout.vertical=input.vertical;if(typeof input.show==='boolean')layout.show=input.show;}return before!==JSON.stringify(layout);}
function stack(n,k,values,locked){
 const wait=locked?[]:values.filter(v=>v>0).sort((a,b)=>a-b);
 const ready=locked?0:maximum[k]-wait.length;
 const fraction=wait.length?clamp(1-wait[0]/cooldown[k],0,1):0;
 const stamp=ready+'-'+Math.floor(fraction*512);
 if(n.drawn===stamp)return;
 const g=n.ring.getContext('2d');
 g.clearRect(0,0,162,162);
 const step=2*Math.PI/maximum[k];
 g.lineWidth=13;g.lineCap='butt';
 for(let i=0;i<maximum[k];i++){
  const start=i*step+.08-Math.PI/2;
  function paint(amount,color){
   g.strokeStyle=color;
   g.beginPath();g.arc(81,81,72,start,start+(step-.16)*amount,false);g.stroke();
  }
  // Explicit RGB: Ultralight 1.4.1 paints translucent strokes at full brightness.
  paint(1,'#29323a');
  if(i<ready)paint(1,colors[k]);
  else if(i===ready&&fraction>0)paint(fraction,['#91be54','#ca7741','#63afcf','#c1a84a'][k]);
 }
 g.globalAlpha=1;n.drawn=stamp;
}
function render(refit=false){if(!state)return;const wasHidden=root.hidden;root.hidden=state.show===false||!layout.show||(!state.editor&&!(Number(state.unlocked)&1));layout.style=1;hud.dataset.style=layout.style?'sf':'dwemer';if(root.hidden)return;
 const kinds=order,nextKey=kinds.join(',');if(key!==nextKey){key=nextKey;hud.textContent='';nodes=new Map();for(const k of kinds){const n=document.createElement('span');n.className='slot';n.dataset.kind=k;n.style.setProperty('--edge',colors[k]);n.innerHTML=`<span class="weapon weapon-${order.indexOf(k)}" aria-hidden="true"><span class="stand"></span><span class="body"></span><span class="barrels"><i></i><i></i><i></i></span><span class="tank"></span></span><canvas class="charge-ring" width="162" height="162" aria-hidden="true"></canvas><span class="lock-mask" hidden aria-hidden="true"><svg class="lock-symbol" viewBox="0 0 24 24"><path d="M7 10V7a5 5 0 0 1 10 0v3M6 10h12v11H6zM12 14v3"/></svg></span>`;n.ring=n.querySelector("canvas.charge-ring");hud.append(n);nodes.set(k,n);}refit=true;}
 for(const k of kinds){const n=nodes.get(k),locked=!(Number(state.unlocked)&(1<<k)),raw=state.remaining?.[k],values=Array.from({length:maximum[k]},(_,i)=>Number.isFinite(raw?.[i])&&raw[i]>=0?raw[i]:cooldown[k]),ready=values.filter(v=>v<=0).length,wait=values.filter(v=>v>0),progress=locked?0:wait.length?clamp(1-Math.min(...wait)/cooldown[k],0,1):1,label=names[k]+' '+ready+'/'+maximum[k],pct=(100*progress).toFixed(1)+'%';
  n.classList.toggle('locked',locked);n.querySelector('.lock-mask').hidden=!locked;stack(n,k,values,locked);n.classList.toggle('empty',!locked&&!ready);n.classList.toggle('charging',!locked&&!!wait.length);const readable=locked?names[k]+(window.TTTDInstalledLanguage==='en'?' Locked':' 미해금'):label;if(n.getAttribute('aria-label')!==readable)n.setAttribute('aria-label',readable);n.setAttribute('aria-pressed',String(!locked&&k===state.selected));if(n.style.getPropertyValue('--progress')!==pct)n.style.setProperty('--progress',pct);
 }if(!kinds.length)root.hidden=true;else if(refit||wasHidden)fit();
}
window.TTTDChargeHUD={root,hud,update(s){if(!s||typeof s!=='object')return;state=s;render(applyLayout(s.layout));},setLayout(s){const changed=applyLayout(s);render(changed);},getLayout(){return {...layout};}};
addEventListener('resize',fit);
})();
