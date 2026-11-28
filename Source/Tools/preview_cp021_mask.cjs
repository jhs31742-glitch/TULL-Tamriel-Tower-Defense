const {chromium}=require('../../.work/ui_test/node_modules/playwright'),fs=require('fs');
const e='G:/SkyrimDev/TTTD/evidence/CP021_ATTACK_CTD_WHEEL';fs.mkdirSync(e+'/mask_frames',{recursive:true});
(async()=>{const b=await chromium.launch({headless:true,executablePath:'C:/Users/jhs31/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:900,height:720}});await p.goto('file:///G:/SkyrimDev/TTTD/assets/Data/PrismaUI/views/TTTD/wheel.html');
 for(let i=0;i<37;i++){
  await p.evaluate(left=>TTTDWheelUpdate({x:5000,y:5000,scale:90,selected:0,unlocked:15,cooldown:left,maintenance:true,armed:true,editor:false,language:0}),60-i*60/36);
  await p.screenshot({path:e+'/mask_frames/'+String(i).padStart(3,'0')+'.png'});
 }
 await p.evaluate(()=>TTTDWheelUpdate({x:5000,y:5000,scale:90,selected:0,unlocked:15,cooldown:33,maintenance:true,armed:true,editor:false,language:0}));await p.screenshot({path:e+'/WHEEL_APPROVAL_A.png'});
}finally{await b.close();}})().catch(e=>{console.error(e);process.exitCode=1});
