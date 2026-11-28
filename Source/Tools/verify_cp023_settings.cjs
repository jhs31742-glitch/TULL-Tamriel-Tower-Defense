const {chromium}=require('../../.work/ui_test/node_modules/playwright'),assert=require('assert'),fs=require('fs');
const root='G:/SkyrimDev/TTTD',out=root+'/evidence/CP023_WHEEL_SETTINGS';
(async()=>{const b=await chromium.launch({headless:true,executablePath:'C:/Users/jhs31/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{
 const p=await b.newPage({viewport:{width:1600,height:900}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto('file:///'+root+'/assets/Data/PrismaUI/views/TTTD/panel.html?preview=1&tab=settings');
 await p.locator('#setting-range').waitFor();assert.equal(await p.locator('#setting-range').textContent(),'사거리 표시 OFF');await p.locator('#setting-range').click();assert.equal(await p.locator('#setting-range').textContent(),'사거리 표시 ON');
 await p.locator('#setting-wheel-shade').click();assert.equal(await p.locator('#setting-wheel-shade').textContent(),'배경 어둡게 OFF');await p.locator('#setting-wheel-reset').click();assert.equal(await p.locator('#setting-wheel-shade').textContent(),'배경 어둡게 ON');assert.equal(await p.locator('#setting-range').textContent(),'사거리 표시 ON');
 await p.locator('#setting-range').click();assert.equal(await p.locator('#setting-range').textContent(),'사거리 표시 OFF');await p.screenshot({path:out+'/SETTINGS_1600.png'});
 await p.goto('file:///'+root+'/assets/Data/PrismaUI/views/TTTD/index.html');
 await p.evaluate(()=>{window.drawCalls=[];const c=document.getElementById('placement-preview').getContext('2d');for(const key of ['stroke','fill','clearRect','setLineDash']){const original=c[key].bind(c);c[key]=function(...args){drawCalls.push({key,args,color:this.strokeStyle});return original(...args)}}TTTDUpdate([{id:-2,rings:[{minimum:false,lines:[[0,.5,1,.5]]},{minimum:true,lines:[[.2,.3,.8,.3]]}]}]);});
 const calls=await p.evaluate(()=>drawCalls);assert.equal(calls.filter(x=>x.key==='stroke').length,2);assert(calls.find(x=>x.key==='stroke').color.includes('129, 219, 237'));assert(calls.findLast(x=>x.key==='stroke').color.includes('239, 98, 92'));assert(!calls.some(x=>x.key==='fill'));assert(calls.filter(x=>x.key==='setLineDash').every(x=>x.args[0].length===0));
 await p.evaluate(()=>{drawCalls=[];TTTDUpdate([]);});assert.deepEqual((await p.evaluate(()=>drawCalls)).map(x=>x.key),['clearRect']);assert.deepEqual(errors,[]);
 fs.writeFileSync(out+'/SETTINGS_TEST.json',JSON.stringify({rangeToggle:'PASS global ON/OFF',wheelShade:'PASS ON/OFF and defaults; range unchanged',rangeCanvas:'PASS cyan and red alpha .55 solid unfilled lines, removal clears buffer',javascriptErrors:errors,runtime:'NOT_RUN'},null,2));console.log('PASS settings and actual HUD range canvas');
 }finally{await b.close();}})().catch(e=>{console.error(e);process.exitCode=1});
