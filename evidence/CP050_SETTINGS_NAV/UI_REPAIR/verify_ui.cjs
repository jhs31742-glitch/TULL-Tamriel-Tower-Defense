const {chromium}=require('G:/SkyrimDev/TTTD/.work/ui_test/node_modules/playwright');
const fs=require('fs'),assert=require('assert');
const e=__dirname,ui='G:/SkyrimDev/TTTD/assets/Data/PrismaUI/views/TTTD';
(async()=>{const b=await chromium.launch({headless:true,executablePath:'C:/Users/jhs31/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{
 const p=await b.newPage({viewport:{width:1600,height:900}}),errors=[],results=[];p.on('pageerror',x=>errors.push(x.message));
 await p.goto('file:///'+ui+'/panel.html?preview=1&tab=global');await p.waitForFunction(()=>typeof TTTDEconomyFixture==='function');
 await p.locator('.tower-choice').filter({hasText:'TTTD 포탑 관리'}).click();
 for(let rank=0;rank<=3;rank++){
  const data=await p.evaluate(rank=>TTTDEconomyFixture({mask:15,starter:true,wrenchClaimed:true,power:true,smith:100,enchant:100,rank:{maintenance_repair:rank}}),rank);
  const c=data.upgrades.find(x=>x.id==='maintenance_repair'),value=10+30*rank;
  assert.equal(data.repairPercent,value);assert(c.description.includes(value+'%'));
  assert.deepEqual(c.descriptionParts.find(x=>typeof x==='object').stages,['40%','70%','100%']);
  const card=p.locator('.upgrade-card').filter({has:p.locator('h4',{hasText:'정비 시 내구도 회복'})});
  assert.equal(await card.locator('.applied-value').innerText(),value+'%');await card.locator('.applied-value').hover();
  assert(await p.locator('#number-tooltip').isVisible());const tooltip=await p.locator('#number-tooltip').innerText();
  assert(tooltip.includes('40% / 70% / 100%'));assert.equal(await p.locator('#number-tooltip .current-stage').count(),rank?1:0);
  if(rank)assert.equal(await p.locator('#number-tooltip .current-stage').innerText(),value+'%');
  await p.screenshot({path:e+'/UI_REPAIR_RANK_'+rank+'.png'});results.push({rank,value,tooltip});
 }
 assert.equal(await p.locator('#build-version').innerText(),'0.6.16-cp050');assert.deepEqual(errors,[]);
 fs.writeFileSync(e+'/UI_TEST.json',JSON.stringify({status:'PASS',results,errors,game:'NOT_LAUNCHED'},null,2));console.log('PASS base10 / current40,70,100 / existing hover40,70,100 / current-stage highlight');
}finally{await b.close()}})().catch(x=>{console.error(x);process.exitCode=1});
