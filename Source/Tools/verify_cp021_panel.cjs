const {chromium}=require('../../.work/ui_test/node_modules/playwright'),assert=require('assert'),fs=require('fs');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'C:/Users/jhs31/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{
 const p=await b.newPage({viewport:{width:1600,height:900}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto('file:///G:/SkyrimDev/TTTD/assets/Data/PrismaUI/views/TTTD/panel.html?preview=1&tab=global&fixture=max');
 const card=p.locator('.upgrade-card').filter({hasText:'공용 포탑 지속시간'});await card.locator('.buy').waitFor();
 await card.locator('.buy').hover();await p.waitForFunction(()=>document.getElementById('upgrade-tooltip').textContent.includes('성장 포인트 소모 없음'));
 assert((await p.locator('#points-ledger').textContent()).includes('사용 22'));assert((await p.locator('#scaling').textContent()).includes('50포인트로 전체 투자 가능'));
 await p.screenshot({path:'G:/SkyrimDev/TTTD/evidence/CP021_ATTACK_CTD_WHEEL/POINT_COST_PREVIEW.png'});
 assert.deepEqual(errors,[]);fs.writeFileSync('G:/SkyrimDev/TTTD/evidence/CP021_ATTACK_CTD_WHEEL/PANEL_TEST.json',JSON.stringify({pointCostTooltip:'PASS zero-point materials-only',previewLedger:'PASS excludes 3 unlocks and shared lifetime',budgetText:'PASS 50 total',javascriptErrors:errors,runtime:'NOT_RUN'},null,2));console.log('PASS point tooltip, preview ledger and budget text');
 }finally{await b.close();}})().catch(e=>{console.error(e);process.exitCode=1});
