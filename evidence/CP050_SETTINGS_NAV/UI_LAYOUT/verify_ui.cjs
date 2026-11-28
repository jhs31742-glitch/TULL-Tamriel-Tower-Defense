const {chromium}=require('G:/SkyrimDev/TTTD/.work/ui_test/node_modules/playwright');
const fs=require('fs'),assert=require('assert');const e=__dirname,ui='G:/SkyrimDev/TTTD/assets/Data/PrismaUI/views/TTTD';
(async()=>{const browser=await chromium.launch({headless:true,executablePath:'C:/Users/jhs31/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{
 const results=[],errors=[];
 for(const viewport of [{width:1600,height:900},{width:1280,height:720}]){
  const page=await browser.newPage({viewport});page.on('pageerror',x=>errors.push(x.message));
  for(const tab of ['towers','global','wrench','settings','debug']){
   await page.goto('file:///'+ui+'/panel.html?preview=1&tab='+tab);await page.waitForFunction(()=>typeof TTTDEconomyFixture==='function');
   await page.evaluate(()=>TTTDEconomyFixture({mask:15,starter:true,wrenchClaimed:true,power:true,smith:100,enchant:100}));
   if(tab==='wrench')await page.locator('.tower-choice').filter({hasText:'TTTD 포탑 관리'}).click();
   assert.equal(await page.locator('.pane-heading,#upgrade-title,#upgrade-hint').count(),0);
   const geometry=await page.evaluate(()=>{const pane=document.querySelector('.upgrade-pane'),stats=document.querySelector('#stats'),list=document.querySelector('#upgrades');const p=pane.getBoundingClientRect(),s=stats.getBoundingClientRect(),l=list.getBoundingClientRect();return {pane:p.top,stats:s.top,list:l.top,border:getComputedStyle(pane).borderTopColor,statsBorder:getComputedStyle(stats).borderTopColor,spacing:l.top-p.top};});
   assert.equal(geometry.border,geometry.statsBorder);assert(geometry.spacing>0&&geometry.spacing<14);
   if(['towers','global','wrench'].includes(tab))assert(Math.abs(geometry.pane-geometry.stats)<1);
   assert(await page.locator('#upgrades').isVisible());assert(await page.locator('#upgrades').evaluate(el=>el.children.length>0));await page.screenshot({path:e+'/UI_'+viewport.width+'_'+tab+'.png'});results.push({viewport,tab,...geometry});
  }
  await page.close();
 }
 assert.deepEqual(errors,[]);fs.writeFileSync(e+'/UI_TEST.json',JSON.stringify({status:'PASS',views:results.length,results,errors,game:'NOT_LAUNCHED'},null,2));console.log('PASS removed heading rows / matching divider colour+height / ten views / no JS errors');
}finally{await browser.close()}})().catch(x=>{console.error(x);process.exitCode=1});
