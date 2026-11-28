from pathlib import Path
import json,re
r=Path('G:/SkyrimDev/TTTD');rows=json.loads((r/'evidence/CP025_ECONOMY/SPEC_STAGES.json').read_text())
p=r/'Source/Native/progression.hpp';s=p.read_text(encoding='utf-8-sig')
s=re.sub(r'o\.owned=s\.unlocked&\(1u<<k\);o\.needs=.*?o\.cost=costs\[f\];',r'o.owned=s.unlocked&(1u<<k);',s)
s=s.replace('o.needs.sum=50.f*k;o.cost={2+2*k,0,k,0,250*k};','')
p.write_text(s,encoding='utf-8')
p=r/'assets/Data/PrismaUI/views/TTTD/panel-preview.js';s=p.read_text(encoding='utf-8-sig')
start=s.index('function card(');end=s.index(' const flat=',start)
data='const economy='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\np.perks=[];\n'
replacement='''function card(id,label,description,group,max,kind=-1){
 const rank=rk(id),stage=economy.find(x=>x.id===id&&x.rank===Math.min(rank+1,max));
 const perkLabels={832525:'강철 제련 퍽',832526:'드웨머 제련 퍽',781975:'마법부여사 퍽'};
 const req=requirements(stage.sum,stage.smith,stage.enchant);
 if(stage.perk)req.push({label:perkLabels[stage.perk],met:p.perks.includes(stage.perk)});
 if(group==='maintenance'&&!p.wrenchClaimed)req.unshift({label:'스패너 · TTTD 포탑 관리 수령',met:false});
 if(group==='tower'&&!(p.mask&(1<<kind)))req.unshift({label:'해당 포탑 설계 해금',met:false});
 if(group==='unlock'&&!p.starter)req.unshift({label:'연사형 기본 설계 수령',met:false});
 const cost=Object.keys(matNames).flatMap((id,i)=>stage.cost[i]?[{id,name:matNames[id],need:stage.cost[i],have:p.materials[id]}]:[]);
 return {id,label,description,group,kind,rank,max,points:stage.points,requirements:req,cost,canBuy:rank<max&&points()>=stage.points&&req.every(r=>r.met)&&cost.every(c=>c.have>=c.need),reason:rank>=max?'최대 단계':'조건 확인'};
}
function snapshot(message){const upgrades=[];
 for(const [id,label,desc,group,max]of [
 ['capacity','동시 설치 한도','동시 설치 가능한 포탑을 1기 늘립니다. 최대 3기.','global',2],
 ['all_life','공용 포탑 지속시간','모든 포탑의 기본 수명을 5초 늘립니다.','global',4],
 ['all_durability','공용 포탑 내구도','공용 내구도를 +50 HP, +10% 강화합니다.','global',3],
 ['maintenance_amount','포탑 정비 숙련','정비 피해 강화량을 10%p 늘립니다.','maintenance',3],
 ['maintenance_time','포탑 정비 지속시간','정비 효과를 5초 더 유지합니다.','maintenance',3],
 ['maintenance_repair','정비 시 내구도 회복','정비 시 최대 내구도의 30/60/90%를 회복합니다.','maintenance',3]])upgrades.push(card(id,label,desc,group,max));
 for(let kind=0;kind<4;kind++){
  if(kind>0&&!(p.mask&(1<<kind)))upgrades.push(card('unlock_'+kind,names[kind]+' 설계 해금','선택 휠의 해당 포탑과 업그레이드를 해금합니다.','unlock',1,kind));
  for(const [field,label]of [['damage','기본 피해량'],['rate',kind===1?'도발 범위 증가':'사격 속도'],['range','사거리']])upgrades.push(card('t'+kind+'_'+field,names[kind]+' '+label,label+' 강화','tower',3,kind));
 }
'''
s=s[:start]+data+replacement+s[end:]
s=s.replace('window.TTTDEditorFixture=function(mode){','window.TTTDEconomyFixture=function(config){Object.assign(p,config);const result=snapshot();update();return result;};\nwindow.TTTDEditorFixture=function(mode){')
p.write_text(s,encoding='utf-8')
p=r/'assets/Data/PrismaUI/views/TTTD/panel-i18n.js';s=p.read_text(encoding='utf-8-sig').replace("'드웨머 제련 퍽':'Dwarven Smithing perk'","'강철 제련 퍽':'Steel Smithing perk','드웨머 제련 퍽':'Dwarven Smithing perk'");p.write_text(s,encoding='utf-8')
for rel in ['Source/Native/progression_panel.inl','Source/Tools/export_balance.cpp','assets/Data/PrismaUI/views/TTTD/panel.html','assets/Data/PrismaUI/views/TTTD/panel-preview.js']:
 p=r/rel;p.write_text(p.read_text(encoding='utf-8-sig').replace('0.5.9-cp024','0.6.0-cp025'),encoding='utf-8')
p=r/'Source/Native/plugin.cpp';p.write_text(p.read_text(encoding='utf-8-sig').replace('0,5,9,0','0,6,0,0'),encoding='utf-8')
p=r/'Source/Native/CMakeLists.txt';p.write_text(p.read_text().replace('VERSION 0.5.9','VERSION 0.6.0'),encoding='utf-8')
print('Economy schedule, native labels and preview synchronized; CP024 combat sources preserved except version metadata')
