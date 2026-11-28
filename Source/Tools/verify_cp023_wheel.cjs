const {chromium}=require('../../.work/ui_test/node_modules/playwright');
const assert=require('assert'),fs=require('fs');
const root='G:/SkyrimDev/TTTD',out=process.env.TTTD_TEST_OUTPUT||root+'/evidence/CP023_WHEEL_SETTINGS';
(async()=>{const browser=await chromium.launch({headless:true,executablePath:"C:/Users/jhs31/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe"});const page=await browser.newPage({viewport:{width:1600,height:900}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto('file:///'+root+'/assets/Data/PrismaUI/views/TTTD/wheel.html');
await page.evaluate(()=>{window.commands=[];window.tttdWheelCommand=t=>commands.push(t)});
async function state(extra={}){await page.evaluate(s=>{commands=[];TTTDWheelUpdate(JSON.stringify(s))},{x:5000,y:5000,scale:100,selected:0,unlocked:15,cooldown:0,armed:true,editor:false,...extra});}
for(const [key,kind]of [['w','0'],['s','1'],['a','2'],['d','3'],['z','z']]){await state();await page.keyboard.press(key);assert.deepEqual(await page.evaluate(()=>commands),[kind]);}
await state({armed:false});await page.keyboard.down('z');assert.deepEqual(await page.evaluate(()=>commands),[]);await page.keyboard.up('z');await page.keyboard.press('z');assert.deepEqual(await page.evaluate(()=>commands),['z']);
await state({unlocked:1});await page.keyboard.press('a');assert.deepEqual(await page.evaluate(()=>commands),[]);assert(await page.locator('[data-kind="2"]').isDisabled());
for(const kind of ['0','1','2','3','z']){await state();await page.locator(`[data-kind="${kind}"]`).click();assert.deepEqual(await page.evaluate(()=>commands),[kind]);}
await state();await page.keyboard.press('Escape');assert.deepEqual(await page.evaluate(()=>commands),['close']);
await state();await page.screenshot({path:out+'/WHEEL_1600.png'});
await state({cooldown:32.5});assert.equal(await page.locator('#cooldown').textContent(),'33');assert.equal(await page.locator('.petal b').first().isVisible(),false);assert.equal(await page.locator('.center .icon image').getAttribute('href'),'images/Wrench.png');await page.keyboard.press('z');assert.deepEqual(await page.evaluate(()=>commands),[]);await page.screenshot({path:out+'/WHEEL_COOLDOWN_1600.png'});await page.keyboard.press('d');assert.deepEqual(await page.evaluate(()=>commands),['3']);
await state({editor:true});await page.locator('#scale').fill('145');const pos=await page.locator('#wheel').boundingBox();await page.mouse.move(pos.x+pos.width/2,pos.y+pos.height/2);await page.mouse.down();await page.mouse.move(1100,500);await page.mouse.up();await page.locator('#save').click();assert.match((await page.evaluate(()=>commands))[0],/^save:\d+:\d+:145:1$/);
await state({shade:false});assert.equal(await page.locator('#shade').isVisible(),false);await state({shade:true});assert(await page.locator('#shade').isVisible());await state({editor:true,shade:false,x:3000,scale:140});await page.locator('#reset').click();assert(await page.locator('#shade-toggle').isChecked());assert.equal(await page.locator('#scale').inputValue(),'100');await page.locator('#save').click();assert.equal((await page.evaluate(()=>commands))[0],'save:5000:5000:100:1');
await state({cooldown:60});assert(await page.locator('#cooldown-mask').isVisible());assert(await page.locator('#cooldown-full').isVisible());
await state({cooldown:20});assert(await page.locator('#cooldown-mask').isVisible());assert(await page.locator('#cooldown-sector').isVisible());assert.equal(await page.locator('#cooldown-full').isVisible(),false);assert((await page.locator('#cooldown-sector').getAttribute('d')).includes(' A50 50 0 0 '));
await state({cooldown:4.21});assert.equal(await page.locator('#cooldown').textContent(),'4.3');
await state({cooldown:0});assert.equal(await page.locator('#cooldown-mask').isVisible(),false);
await state({editor:true});await page.keyboard.press('w');assert.deepEqual(await page.evaluate(()=>commands),[]);await page.locator('#cancel').click();assert.deepEqual(await page.evaluate(()=>commands),['close']);
for(const [width,height] of [[1280,720],[2560,1080],[800,600]]){await page.setViewportSize({width,height});await state({x:10000,y:10000,scale:180});const boxes=await page.locator('[data-kind]').evaluateAll(nodes=>nodes.map(n=>{const r=n.getBoundingClientRect();return{x:r.x,y:r.y,right:r.right,bottom:r.bottom}}));for(const b of boxes)assert(b.x>=0&&b.y>=0&&b.right<=width+1&&b.bottom<=height+1,JSON.stringify(b));}
await page.setViewportSize({width:1280,height:720});await state({editor:true});await page.screenshot({path:out+'/EDITOR_1280.png'});assert.deepEqual(errors,[]);
await browser.close();const result={keyboard:'W S A D Z PASS',heldZ:'PASS release required',mouse:'all five PASS',locked:'PASS',escape:'PASS',editor:'drag scale save cancel PASS',viewport:'800x600 1280x720 1600x900 2560x1080 PASS',errors,runtime:'NOT_RUN'};fs.writeFileSync(out+'/UI_TEST.json',JSON.stringify(result,null,2));console.log(result);
})().catch(e=>{console.error(e);process.exitCode=1});




