#include "progression.hpp"
#include <iostream>
#include <cstring>
using namespace tttd::growth;
int main(){
 State base;base.earned=50;base.starter=base.toolClaimed=base.power=1;base.unlocked=15;
 std::array<unsigned,5> totals{};unsigned points=0,free=0;std::array<unsigned,4> perks{};
 for(const auto& row:economyStages){
  State s=base;if(row.index<rankCount)s.ranks[row.index]=row.rank-1;else s.unlocked&=~(1u<<(row.index-21));s.spent=investment(s);
  auto o=offer(s,row.index);if(o.rank+1!=row.rank||o.points!=row.points||!valid(s))return 1;
  if(!canBuy(s,o,100,100,true,row.cost))return 2;
  const auto saved=s;const auto inventory=row.cost;
  if(row.perk){if(canBuy(s,o,100,100,false,inventory))return 3;}
  for(unsigned m=0;m<5;++m){totals[m]+=row.cost[m];if(row.cost[m]){auto shortfall=inventory;--shortfall[m];if(canBuy(s,o,100,100,true,shortfall))return 4;}}
  if(o.needs.smith&&canBuy(s,o,o.needs.smith-1,100,true,inventory))return 5;
  if(o.needs.enchant&&canBuy(s,o,100,o.needs.enchant-1,true,inventory))return 6;
  if(o.needs.sum>o.needs.smith+o.needs.enchant&&canBuy(s,o,o.needs.smith,o.needs.sum-o.needs.smith-1,true,inventory))return 7;
  if(std::memcmp(&saved,&s,sizeof(s))||inventory!=row.cost)return 8; // rejected checks cannot mutate ledger/materials
  if(!commit(s,row.index)||s.spent!=saved.spent+row.points)return 9;
  points+=row.points;free+=row.points==0;
  const auto bucket=row.perk==0?0:row.perk==steelSmithing?1:row.perk==dwarvenSmithing?2:3;++perks[bucket];
 }
 if(totals!=std::array<unsigned,5>{73,118,103,42,21750}||points!=50||free!=7||perks!=std::array<unsigned,4>{19,10,12,16})return 10;
 State s=base;s.ranks[Capacity]=1;s.spent=1;auto cap=offer(s,Capacity);auto inv=cap.cost;
 if(!canBuy(s,cap,45,65,true,inv)||!canBuy(s,cap,75,35,true,inv)||canBuy(s,cap,44,66,true,inv)||canBuy(s,cap,76,34,true,inv)||canBuy(s,cap,45,64,true,inv)||canBuy(s,cap,45,65,false,inv))return 11;
 for(unsigned k=1;k<4;++k){s=base;s.unlocked&=~(1u<<k);auto o=offer(s,21+k);const float threshold=k==1?45:k==2?90:125;if(o.needs.sum!=threshold||o.points!=0||!canBuy(s,o,threshold,0,true,o.cost)||canBuy(s,o,threshold-1,0,true,o.cost))return 12;}
 State full=base;std::array<unsigned,5> materials{73,118,103,42,21750};unsigned purchases=0;
 full.unlocked=1;
 auto buy=[&](unsigned i){auto o=offer(full,i);if(!canBuy(full,o,100,100,true,materials))return false;auto candidate=full;if(!commit(candidate,i))return false;for(unsigned m=0;m<5;++m)materials[m]-=o.cost[m];full=candidate;++purchases;return true;};
 for(unsigned i=22;i<25;++i)if(!buy(i))return 13;
 for(unsigned i=0;i<rankCount;++i)if(i!=AllLife&&isOffer(i))for(unsigned rank=0;rank<maxima[i];++rank)if(!buy(i))return 14;
 if(full.spent!=50||available(full)!=0)return 15;
 for(unsigned rank=0;rank<4;++rank)if(!buy(AllLife))return 16; // zero point purchases still consume exact resources at 0 points
 if(purchases!=57||full.ranks!=maxima||materials!=std::array<unsigned,5>{}||!valid(full))return 17;
 for(unsigned i=0;i<25;++i)if(isOffer(i)){auto o=offer(full,i);if(canBuy(full,o,100,100,true,materials)||commit(full,i))return 18;}
 std::cout<<"PASS 57 stages; 50 points / 7 free; materials 73/118/103/42/21750; perks 19/10/12/16; each resource/skill/perk rejection; capacity AND boundaries; unlock thresholds; exact all-stage purchase without overspend; completed ranks stable without perks\n";
}
