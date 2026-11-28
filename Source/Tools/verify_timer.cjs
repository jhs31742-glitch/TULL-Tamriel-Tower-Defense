const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('G:/SkyrimDev/TTTD/assets/Data/PrismaUI/views/TTTD/index.html','utf8');
const calls=[],ctx={fillText(...v){calls.push(['text',...v])},clearRect(...v){calls.push(['clear',...v])},beginPath(){calls.push(['begin'])},moveTo(){},lineTo(){},closePath(){},stroke(){calls.push(['stroke',this.strokeStyle])},setLineDash(v){calls.push(['dash',v])}};
const children=[],node=()=>({style:{},hidden:false,textContent:'',setAttribute(k,v){this[k]=v}}),preview={width:0,height:0,getContext:()=>ctx};
const document={getElementById:id=>{assert.equal(id,'placement-preview');return preview},body:{append:n=>children.push(n)},createElement:()=>{const n=node();n.path=node();n.number=node();n.health=node();n.querySelector=s=>s==='path'?n.path:s==='.number'?n.number:n.health;return n}};
const handlers={},window={innerWidth:1600,innerHeight:900,addEventListener:(e,fn)=>handlers[e]=fn};const context={document,window,Math,JSON,Array};vm.createContext(context);vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],context);const update=window.TTTDUpdate;
update(JSON.stringify([{id:0,x:.2,y:.3,fraction:1,seconds:30,health:150,maxHealth:300},{id:2,x:.7,y:.8,fraction:.25,seconds:7.3,health:10,maxHealth:100},{id:-1,valid:true,points:[[.2,.3],[.4,.3],[.3,.4]]}]));
assert.equal(children.length,3);assert.equal(children[0].style.left,'20%');assert.equal(children[2].number.textContent,8);assert.equal(children[1].hidden,true);assert.equal(children[0].health.style.width,'50%');assert.equal(children[2].health.style.background,'#ef806c');assert.deepEqual(calls[0],['clear',0,0,1600,900]);assert(calls.some(x=>x[0]==='stroke'&&x[1]==='#79e5db'));assert.equal(ctx.fill,undefined);
calls.length=0;update([{id:-1,valid:false,points:[[.1,.1],[.3,.1],[.2,.3]]}]);assert.equal(calls[0][0],'clear');assert(calls.some(x=>x[0]==='stroke'&&x[1]==='#ed796b'));
calls.length=0;update([{id:-1,valid:true,key:'A',points:[[.1,.1],[.3,.1],[.2,.3]]}]);assert(calls.some(c=>c[0]==='text'&&c[1]==='A'));calls.length=0;update('[]');assert(children.every(n=>n.hidden));assert.deepEqual(calls,[['clear',0,0,1600,900]]);
window.innerWidth=1280;window.innerHeight=720;handlers.resize();assert.deepEqual(calls.at(-1),['clear',0,0,1280,720]);update('broken');update({});
console.log('PASS actual HUD entrypoint: 3 timers/HP; transparent full-canvas clear before each draw; valid/invalid ring; removal/resize clear; no filled preview; invalid payload guards. In-game rendering/FG ghosting remain QA.');

