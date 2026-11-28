/* UI draft only. No SKSE, inventory, saves, spells or combat calls. */
(function(){'use strict';
const names=['연사형','방사형','장거리형','박격포형'];
const matNames={dwemer:'드웨머 주괴',iron:'철 주괴',steel:'강철 주괴',corundum:'강옥',gold:'골드(셉팀)'};
const p={level:43,smith:60,enchant:45,starter:false,wrenchClaimed:false,mask:0,power:false,rank:{},materials:{dwemer:100,iron:100,steel:100,corundum:100,gold:10000},active:[],powerCD:0,devMask:0,settings:{rangeDisplay:false,wheelShade:true,placementPreview:true,language:'ko',damagePercent:100,durabilityPercent:100,durabilitySupported:true,developerAvailable:true,developer:true}};
const pointCost=id=>id==='all_life'||id.startsWith('unlock_')?0:1;const rk=id=>p.rank[id]||0,spent=()=>Object.entries(p.rank).reduce((sum,[id,rank])=>sum+rank*pointCost(id),0),points=()=>Math.max(0,Math.min(50,p.level)-spent());
function requirements(sum,smith=0,enchant=0,perk=''){const q=[];if(sum)q.push({label:'제련 + 마법부여 합산 '+sum+' 이상',met:p.smith+p.enchant>=sum});if(smith)q.push({label:'제련 '+smith+' 이상',met:p.smith>=smith});if(enchant)q.push({label:'마법부여 '+enchant+' 이상',met:p.enchant>=enchant});if(perk)q.push({label:perk,met:false});return q;}
function card(id,label,description,group,max,needs,items,kind=-1){const revised={};for(const [key,n] of Object.entries(items)){const k=['gear','cog','gyro'].includes(key)?'gold':key;revised[k]=(revised[k]||0)+n*(k==='gold'?100:1);}items=revised;const rank=rk(id),req=needs.slice();if(group==='maintenance'&&!p.wrenchClaimed)req.unshift({label:'스패너 · TTTD 포탑 관리 수령',met:false});if(group==='tower'&&!(p.mask&(1<<kind)))req.unshift({label:'해당 포탑 설계 해금',met:false});const cost=Object.entries(items).map(([id,n])=>({id,name:matNames[id],need:n*(rank+1),have:p.materials[id]}));return {id,label,description,group,kind,rank,max,points:pointCost(id),requirements:req,cost,canBuy:rank<max&&points()>=pointCost(id)&&req.every(r=>r.met)&&cost.every(c=>c.have>=c.need),reason:rank>=max?'최대 단계':'조건 확인'};}
function snapshot(message){const upgrades=[];
 let rank=rk('capacity');upgrades.push(card('capacity','동시 설치 한도','동시 설치 가능한 포탑을 1기 늘립니다. 최대 3기.','global',2,requirements(50+30*rank,20+10*rank,10+10*rank),{dwemer:2,iron:4,gear:1}));
 rank=rk('all_life');upgrades.push(card('all_life','공용 포탑 지속시간','모든 포탑의 기본 수명을 5초 늘립니다.','global',4,requirements(30+25*rank,0,20+10*rank),{dwemer:1,cog:2,corundum:1}));
 rank=rk('all_durability');upgrades.push(card('all_durability','공용 포탑 내구도','공용 내구도를 +50 HP, +10% 강화합니다. 정수 보정 후 비율을 적용하는 시안입니다.','global',3,requirements(40+30*rank,20+10*rank),{dwemer:3,steel:4,gear:1}));
 rank=rk('maintenance_amount');upgrades.push(card('maintenance_amount','포탑 정비 숙련','스패너·TTTD 포탑 관리의 피해 강화량을 공통으로 10%p 늘립니다.','maintenance',3,requirements(30+25*rank,15+10*rank),{iron:5,steel:3,gear:1}));
 rank=rk('maintenance_time');upgrades.push(card('maintenance_time','포탑 정비 지속시간','스패너·TTTD 포탑 관리의 강화 효과를 공통으로 5초 더 유지합니다.','maintenance',3,requirements(40+25*rank,0,15+10*rank),{dwemer:2,cog:2}));
 rank=rk('maintenance_repair');upgrades.push(card('maintenance_repair','정비 시 내구도 회복','정비 시 최대 내구도의 '+[30,60,90,90][rank]+'%를 회복합니다. 단계별 30% / 60% / 90%.','maintenance',3,requirements(50+25*rank,20,20+10*rank),{dwemer:3,corundum:2,cog:2}));
 for(let kind=0;kind<4;kind++){
  if(kind>0&&!(p.mask&(1<<kind))){const id='unlock_'+kind;const c=card(id,names[kind]+' 설계 해금','선택 휠의 해당 포탑과 업그레이드를 해금합니다.','unlock',1,requirements(50*kind),{dwemer:2+kind*2,gear:kind,gyro:kind},kind);if(!p.starter){c.requirements.unshift({label:'연사형 기본 설계 수령',met:false});c.canBuy=false;}upgrades.push(c);}
  for(const [field,label,desc,needs,items]of [['damage','기본 피해량','기본 피해량을 10% 추가 강화합니다.',[30,20,0],{dwemer:2,iron:3}],['rate',kind===1?'도발 범위 증가':'사격 속도',kind===1?'공격 시 도발 범위를 10% 늘립니다. 방사 주기는 변경하지 않습니다.':'사격 속도를 8% 늘립니다.',[50,25,0],{steel:3,gear:1}],['range','사거리','사거리를 10% 늘립니다.',[40,0,20],{corundum:2,gyro:1}]]){const id='t'+kind+'_'+field,rank=rk(id);upgrades.push(card(id,names[kind]+' '+label,desc,'tower',3,requirements(needs[0]+25*rank,needs[1]?needs[1]+10*rank:0,needs[2]?needs[2]+10*rank:0,rank>=2?(needs[1]?'드웨머 제련 퍽':'마법부여사 퍽'):''),items,kind));}
 }
 const flat=50*rk('all_durability'),percent=10*rk('all_durability');
 const towers=names.map((name,i)=>({name,unlocked:!!((p.mask|p.devMask)&(1<<i)),damage:[7,18,90,44][i]*(1+(p.smith+p.enchant)/100)*(1+.1*rk('t'+i+'_damage'))*p.settings.damagePercent/100,rate:[6,4,.35,.6][i]*(i===1?1:1+.08*rk('t'+i+'_rate')),rangePct:[100,100,1230/7,150][i]*(1+.1*rk('t'+i+'_range')),lifetime:30+5*rk('all_life'),durability:Math.round(([300,1200,220,260][i]+flat)*(1+percent/100)*p.settings.durabilityPercent/100),tauntRange:900*(1+.1*rk('t'+i+'_rate'))}));
 // Every numeric upgrade describes the current applied rank, never the next rank.
 const part=(value,stages,rank)=>({value,stages,rank});
 for(const c of upgrades){const r=c.rank;let parts;
  if(c.id==='capacity')parts=['동시에 설치할 수 있는 포탑은 ',part((1+r)+'기',['2기','3기'],r),'입니다.'];
  else if(c.id==='all_life')parts=['모든 포탑의 기본 수명이 ',part((30+5*r)+'초',['35초','40초','45초','50초'],r),'입니다.'];
  else if(c.id==='all_durability')parts=['모든 포탑의 내구도를 ',part('+'+(50*r)+' HP',['+50 HP','+100 HP','+150 HP'],r),' 및 ',part('+'+(10*r)+'%',['+10%','+20%','+30%'],r),' 강화합니다.'];
  else if(c.id==='maintenance_amount')parts=['정비 시 포탑의 피해량을 ',part((30+10*r)+'%',['40%','50%','60%'],r),' 강화합니다. 스패너·TTTD 포탑 관리에 공통 적용됩니다.'];
  else if(c.id==='maintenance_time')parts=['정비 강화 효과가 ',part((20+5*r)+'초',['25초','30초','35초'],r),' 지속됩니다. 스패너·TTTD 포탑 관리에 공통 적용됩니다.'];
  else if(c.id==='maintenance_repair')parts=['정비 시 최대 내구도의 ',part((30*r)+'%',['30%','60%','90%'],r),'를 회복합니다.'];
  else if(c.group==='tower'){const field=c.id.split('_')[1];
   if(field==='damage')parts=['기본 피해량을 ',part((10*r)+'%',['10%','20%','30%'],r),' 추가 강화합니다.'];
   else if(field==='rate'&&c.kind===1)parts=['공격 시 도발 범위를 ',part((10*r)+'%',['10%','20%','30%'],r),' 늘립니다.'];
   else if(field==='rate')parts=['사격 속도를 ',part((8*r)+'%',['8%','16%','24%'],r),' 높입니다.'];
   else if(field==='range')parts=['사거리를 ',part((10*r)+'%',['10%','20%','30%'],r),' 늘립니다.'];
  }
  if(parts){c.descriptionParts=parts;c.description=parts.map(p=>typeof p==='string'?p:p.value).join('');}
 }
 return {version:5,buildVersion:"0.5.9-cp024",dev:p.settings.developer,settings:{...p.settings},runtime:'UI PREVIEW · 인벤토리·전투는 샘플 데이터',playerLevel:p.level,points:{earned:Math.min(50,p.level),spent:spent(),available:points()},skills:{smithing:p.smith,enchanting:p.enchant},starter:p.starter,wrenchClaimed:p.wrenchClaimed,capacity:1+rk('capacity'),baseLifetime:30+5*rk('all_life'),sharedDurability:{flat,percent},repairPercent:30*rk('maintenance_repair'),materials:Object.entries(matNames).map(([id,name])=>({id,name,count:p.materials[id]})),towers,upgrades,wrench:{amount:30+10*rk('maintenance_amount'),duration:20+5*rk('maintenance_time')},power:{amount:30+10*rk('maintenance_amount'),duration:20+5*rk('maintenance_time'),unlocked:p.power,remaining:p.powerCD},active:p.active,message:message||''};
}
function update(message){window.TTTDPanelUpdate(snapshot(message));}
window.TTTDEditorFixture=function(mode){p.starter=mode!=='locked';p.mask=mode==='locked'?0:15;p.wrenchClaimed=mode==='max';p.power=p.wrenchClaimed;p.smith=mode==='max'?100:60;p.enchant=mode==='max'?100:45;p.rank={};if(mode==='max'){for(const id of ['capacity','all_life','all_durability','maintenance_amount','maintenance_time','maintenance_repair'])p.rank[id]=2;for(let k=0;k<4;k++)for(const field of ['damage','rate','range'])p.rank['t'+k+'_'+field]=1;}update();};
window.tttdPreviewAction=function(token){if(token==='close'){window.TTTDPanelNotice('UI 시안입니다. 게임을 닫거나 변경하지 않습니다.');return;}if(token.startsWith('settings:')){const [_,key,value]=token.split(':');if(key==='range')p.settings.rangeDisplay=value==='1';if(key==='wheelshade')p.settings.wheelShade=value==='1';if(key==='wheelreset')p.settings.wheelShade=true;if(key==='preview'&&['0','1'].includes(value))p.settings.placementPreview=value==='1';if(key==='language'&&['ko','en'].includes(value))p.settings.language=value;if((key==='damage'||key==='durability')&&Number(value)>=25&&Number(value)<=500)p.settings[key==='damage'?'damagePercent':'durabilityPercent']=Number(value);if(key==='dev')p.settings.developer=value==='1';update();return;}if(token==='claim:wrench'){if(!p.wrenchClaimed){p.wrenchClaimed=p.power=true;update('스패너 · TTTD 포탑 관리 수령 시안');}return;}if(token==='claim:rapid'){if(!p.starter){p.starter=true;p.mask|=1;update('기본 설계 수령 · UI 시안');}return;}if(token.startsWith('buy:')){const id=token.slice(4),c=snapshot().upgrades.find(c=>c.id===id);if(!c?.canBuy)return;c.cost.forEach(m=>p.materials[m.id]-=m.need);if(id.startsWith('unlock_'))p.mask|=1<<Number(id.slice(7));else p.rank[id]=rk(id)+1;update(c.label+' 투자 완료 · 시안');return;}if(token==='debug:materials'){Object.keys(p.materials).forEach(k=>p.materials[k]+=100);update('샘플 재료 +100');return;}if(token==='debug:kit'){p.devMask=15;p.wrenchClaimed=p.power=true;update('샘플 설계·정비 장비 활성');return;}if(token==='debug:spells')p.devMask=15;if(token==='debug:cooldowns')p.powerCD=0;if(token==='debug:recall')p.active=[];update();};
const initialExample=new URLSearchParams(location.search).get('fixture');
if(initialExample==='max'||initialExample==='maintenance3'){window.TTTDEditorFixture('max');if(initialExample==='maintenance3'){p.rank.maintenance_repair=3;update();}}else update();
})();






