from pathlib import Path
import re,json,collections
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP025_ECONOMY'
spec=(e/'USER_CONFIRMED_SPEC.txt').read_text(encoding='utf-8-sig')
ids=['capacity','all_life','maintenance_amount','maintenance_time','all_durability','maintenance_repair']
mapping={x:i for i,x in enumerate(ids)}
mapping.update({f't{k}_{field}':6+4*k+f for k in range(4) for f,field in enumerate(['damage','rate','range'])})
mapping.update({f'unlock_{k}':21+k for k in range(1,4)})
perks={'없음':0,'강철 제련':0xCB40D,'드웨머 제련':0xCB40E,'마법부여사':0xBEE97}
rows=[]
for line in spec.splitlines():
 cells=[x.strip().strip('`') for x in line.strip().strip('|').split('|')]
 if len(cells)!=12 or cells[0] not in mapping or not cells[1].isdigit():continue
 nums=list(map(int,cells[1:11]));rank,points,dw,iron,steel,cor,gold,total,smith,enchant=nums
 rows.append(dict(id=cells[0],index=mapping[cells[0]],rank=rank,points=points,cost=[dw,iron,steel,cor,gold],sum=total,smith=smith,enchant=enchant,perk=perks[cells[11]]))
assert len(rows)==57 and len({(x['id'],x['rank']) for x in rows})==57
assert sum(x['points'] for x in rows)==50
assert [sum(x['cost'][i] for x in rows) for i in range(5)]==[73,118,103,42,21750]
assert collections.Counter(x['perk'] for x in rows)=={0:19,0xCB40D:10,0xCB40E:12,0xBEE97:16}
(e/'SPEC_STAGES.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
header='''#pragma once
#include <array>
#include <cstdint>
namespace tttd::growth {
// USER_CONFIRMED CP025: costs are per stage, never multiplied by rank.
inline constexpr std::uint32_t steelSmithing=0xCB40D,dwarvenSmithing=0xCB40E,enchanter=0xBEE97;
struct EconomyStage {unsigned index,rank,points,sum,smith,enchant,perk;std::array<std::uint32_t,5> cost;};
inline constexpr std::array<EconomyStage,57> economyStages{{
'''
for x in rows:
 header+=' {'+','.join(str(x[k]) for k in ['index','rank','points','sum','smith','enchant'])+f",0x{x['perk']:X},"+'{'+','.join(map(str,x['cost']))+'}}, // '+x['id']+'\n'
header+='''}};
constexpr const EconomyStage* economyStage(unsigned index,unsigned rank){for(const auto& row:economyStages)if(row.index==index&&row.rank==rank)return &row;return nullptr;}
}
'''
(r/'Source/Native/economy_schedule.hpp').write_text(header,encoding='utf-8')
print(json.dumps({'stages':len(rows),'points':50,'materials':[73,118,103,42,21750],'perks':dict(collections.Counter(x['perk'] for x in rows))}))
