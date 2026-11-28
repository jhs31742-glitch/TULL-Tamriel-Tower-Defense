const {chromium}=require('../../.work/ui_test/node_modules/playwright'),assert=require('assert'),fs=require('fs');
const root='G:/SkyrimDev/TTTD',out=root+'/evidence/CP026_IMPLEMENTATION',rows=JSON.parse(fs.readFileSync(out+'/SPEC_STAGES.json','utf8'));
(async()=>{const b=await chromium.launch({headless:true,executablePath:'C:/Users/jhs31/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{
 const p=await b.newPage({viewport:{width:1600,height:900}}),errors=[];p.on('pageerror',x=>errors.push(x.message));
 await p.goto('file:///'+root+'/assets/Data/PrismaUI/views/TTTD/panel.html?preview=1');await p.waitForFunction(()=>typeof TTTDEconomyFixture==='function');
 for(const row of rows){
  const state=await p.evaluate(row=>TTTDEconomyFixture({level:50,smith:100,enchant:100,starter:true,wrenchClaimed:true,power:true,mask:row.id.startsWith('unlock_')?15&~(1<<Number(row.id.slice(7))):15,rank:{[row.id]:row.rank-1},perks:[832525,832526,781975],materials:{dwemer:1000,iron:1000,steel:1000,corundum:1000,gold:100000}}),row);
  const card=state.upgrades.find(x=>x.id===row.id);assert(card&&card.canBuy,row.id+'/'+row.rank);
  assert.equal(card.points,row.points);const keys=['dwemer','iron','steel','corundum','gold'];assert.deepEqual(keys.map(id=>card.cost.find(c=>c.id===id)?.need||0),row.cost);
  if(row.perk){const denied=await p.evaluate(()=>TTTDEconomyFixture({perks:[]}));assert.equal(denied.upgrades.find(x=>x.id===row.id).canBuy,false);}
 }
 await p.evaluate(()=>TTTDEconomyFixture({rank:{t0_damage:1},perks:[],mask:15,smith:100,enchant:100}));
 const upgrade=p.locator('.upgrade-card').filter({hasText:'연사형 기본 피해량'});
 await upgrade.locator('button').hover();await p.locator('#upgrade-tooltip').waitFor({state:'visible'});const tip=await p.locator('#upgrade-tooltip').innerText();
 assert(tip.includes('강철 제련 퍽')&&tip.includes('220')&&tip.includes('55'),tip);
 await p.screenshot({path:out+'/STEEL_PERK_REQUIREMENT.png'});
 const before=await p.evaluate(()=>TTTDEconomyFixture({rank:{capacity:1},smith:44,enchant:66,perks:[832526]}));assert(!before.upgrades.find(x=>x.id==='capacity').canBuy);
 const after=await p.evaluate(()=>TTTDEconomyFixture({smith:45,enchant:65}));assert(after.upgrades.find(x=>x.id==='capacity').canBuy);
 assert.deepEqual(errors,[]);fs.writeFileSync(out+'/UI_TEST.json',JSON.stringify({stages:57,costAndPerkAgreement:'PASS',capacityAndBoundary:'PASS',renderedSteelTooltip:'PASS',errors,runtime:'NOT_RUN'},null,2));console.log('PASS 57 UI stages / exact costs and perks / rendered steel tooltip / capacity boundary');
 }finally{await b.close();}})().catch(x=>{console.error(x);process.exitCode=1});

