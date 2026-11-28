#pragma once
#include <array>
#include <cstdint>
namespace tttd::growth {
// USER_CONFIRMED CP025: costs are per stage, never multiplied by rank.
inline constexpr std::uint32_t steelSmithing=0xCB40D,dwarvenSmithing=0xCB40E,enchanter=0xBEE97;
struct EconomyStage {unsigned index,rank,points,sum,smith,enchant,perk;std::array<std::uint32_t,5> cost;};
inline constexpr std::array<EconomyStage,57> economyStages{{
 {6,1,1,30,20,0,0x0,{0,4,0,0,80}}, // t0_damage
 {6,2,1,55,30,0,0xCB40D,{1,3,2,0,220}}, // t0_damage
 {6,3,1,80,40,0,0xCB40E,{2,2,3,1,510}}, // t0_damage
 {7,1,1,40,20,0,0x0,{0,3,1,0,100}}, // t0_rate
 {7,2,1,65,30,0,0xCB40D,{1,3,2,0,260}}, // t0_rate
 {7,3,1,90,40,0,0xCB40E,{2,2,3,1,550}}, // t0_rate
 {8,1,1,50,0,20,0x0,{0,2,0,0,120}}, // t0_range
 {8,2,1,75,0,30,0xBEE97,{1,1,1,1,270}}, // t0_range
 {8,3,1,100,0,40,0xBEE97,{2,1,2,2,550}}, // t0_range
 {10,1,1,30,20,0,0x0,{0,3,1,0,110}}, // t1_damage
 {10,2,1,55,30,0,0xCB40D,{1,3,2,0,270}}, // t1_damage
 {10,3,1,80,40,0,0xCB40E,{2,2,3,1,600}}, // t1_damage
 {11,1,1,40,20,0,0x0,{0,2,1,0,140}}, // t1_rate
 {11,2,1,65,30,0,0xCB40D,{1,2,2,0,320}}, // t1_rate
 {11,3,1,90,40,0,0xCB40E,{2,1,3,1,640}}, // t1_rate
 {12,1,1,50,0,20,0x0,{0,2,0,0,130}}, // t1_range
 {12,2,1,75,0,30,0xBEE97,{1,1,1,1,300}}, // t1_range
 {12,3,1,100,0,40,0xBEE97,{2,1,2,2,600}}, // t1_range
 {14,1,1,30,20,0,0x0,{0,2,1,0,150}}, // t2_damage
 {14,2,1,55,30,0,0xCB40D,{1,2,2,1,380}}, // t2_damage
 {14,3,1,80,40,0,0xCB40E,{3,1,2,2,760}}, // t2_damage
 {15,1,1,40,20,0,0x0,{0,2,1,0,120}}, // t2_rate
 {15,2,1,65,30,0,0xCB40D,{1,2,2,1,320}}, // t2_rate
 {15,3,1,90,40,0,0xCB40E,{2,1,3,1,640}}, // t2_rate
 {16,1,1,50,0,20,0x0,{0,1,1,0,140}}, // t2_range
 {16,2,1,75,0,30,0xBEE97,{1,1,2,1,360}}, // t2_range
 {16,3,1,100,0,40,0xBEE97,{2,0,2,2,720}}, // t2_range
 {18,1,1,30,20,0,0x0,{0,2,2,0,150}}, // t3_damage
 {18,2,1,55,30,0,0xCB40D,{1,2,3,1,380}}, // t3_damage
 {18,3,1,80,40,0,0xCB40E,{3,1,3,2,810}}, // t3_damage
 {19,1,1,40,20,0,0x0,{0,2,1,0,130}}, // t3_rate
 {19,2,1,65,30,0,0xCB40D,{1,2,2,1,340}}, // t3_rate
 {19,3,1,90,40,0,0xCB40E,{2,1,3,2,680}}, // t3_rate
 {20,1,1,50,0,20,0x0,{0,1,1,0,140}}, // t3_range
 {20,2,1,75,0,30,0xBEE97,{1,1,2,1,360}}, // t3_range
 {20,3,1,100,0,40,0xBEE97,{2,0,2,2,720}}, // t3_range
 {0,1,1,50,20,10,0x0,{1,5,1,0,210}}, // capacity
 {0,2,1,110,45,35,0xCB40E,{4,6,4,1,680}}, // capacity
 {1,1,0,30,0,20,0x0,{0,2,0,0,130}}, // all_life
 {1,2,0,55,0,30,0xBEE97,{1,2,1,0,260}}, // all_life
 {1,3,0,80,0,40,0xBEE97,{2,1,2,1,420}}, // all_life
 {1,4,0,105,0,50,0xBEE97,{3,0,2,2,680}}, // all_life
 {2,1,1,30,15,0,0x0,{0,4,1,0,80}}, // maintenance_amount
 {2,2,1,55,25,0,0xCB40D,{1,4,2,0,210}}, // maintenance_amount
 {2,3,1,80,35,0,0xCB40E,{2,3,3,1,510}}, // maintenance_amount
 {3,1,1,40,0,15,0x0,{0,2,0,0,110}}, // maintenance_time
 {3,2,1,65,0,25,0xBEE97,{1,2,1,1,280}}, // maintenance_time
 {3,3,1,90,0,35,0xBEE97,{2,1,2,2,610}}, // maintenance_time
 {4,1,1,40,20,0,0x0,{0,4,2,0,150}}, // all_durability
 {4,2,1,65,30,0,0xCB40D,{1,3,3,0,340}}, // all_durability
 {4,3,1,90,40,0,0xCB40E,{3,2,3,1,720}}, // all_durability
 {5,1,1,50,20,20,0x0,{0,3,1,0,150}}, // maintenance_repair
 {5,2,1,75,30,30,0xBEE97,{1,3,2,1,380}}, // maintenance_repair
 {5,3,1,100,40,40,0xBEE97,{2,2,3,2,760}}, // maintenance_repair
 {22,1,0,45,0,0,0x0,{2,3,1,0,300}}, // unlock_1
 {23,1,0,90,0,0,0xBEE97,{4,2,2,1,680}}, // unlock_2
 {24,1,0,125,0,0,0xCB40E,{5,2,3,2,1020}}, // unlock_3
}};
constexpr const EconomyStage* economyStage(unsigned index,unsigned rank){for(const auto& row:economyStages)if(row.index==index&&row.rank==rank)return &row;return nullptr;}
}
