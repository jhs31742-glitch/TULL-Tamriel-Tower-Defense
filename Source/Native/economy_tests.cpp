#include "progression.hpp"
#include <iostream>
#include <cstring>
using namespace tttd::growth;
bool near(float a,float b){return std::abs(a-b)<.001f;}
int main(){
 State initial;initial.earned=50;claim(initial,false);claim(initial,true);initial.unlocked=15;
 for(unsigned rank=0;rank<3;++rank){State s;s.ranks[BlastRadius]=rank;const float expected[]{300,320,380};if(!near(blastRadius(s),expected[rank]))return 36;}
 unsigned points=0,free=0;std::array<unsigned,5> totals{};
 for(const auto& row:economyStages){State s=initial;if(row.index<rankCount)s.ranks[row.index]=row.rank-1;else s.unlocked&=~(1u<<(row.index-unlockFirst+1));s.spent=investment(s);auto o=offer(s,row.index);
  if(!meetsPerks(o.needs,[&](unsigned id){return id==row.perk||id==row.perk2;}))return 33;
  if(row.alternative&&!meetsPerks(o.needs,[&](unsigned id){return id==row.alternative||id==row.perk2;}))return 34;
  if(row.perk2&&meetsPerks(o.needs,[&](unsigned id){return id==row.perk||id==row.alternative;}))return 35;
  if(!valid(s)||o.points!=row.points||o.rank+1!=row.rank||!canBuy(s,o,100,100,true,row.cost,50))return 1;
  if(row.level&&canBuy(s,o,100,100,true,row.cost,row.level-1))return 2;
  if((row.perk||row.perk2)&&canBuy(s,o,100,100,false,row.cost,50))return 3;
  if(row.smith&&canBuy(s,o,row.smith-1,100,true,row.cost,50))return 4;
  if(row.enchant&&canBuy(s,o,100,row.enchant-1,true,row.cost,50))return 5;
  for(unsigned m=0;m<5;++m){totals[m]+=row.cost[m];if(row.cost[m]){auto low=row.cost;--low[m];if(canBuy(s,o,100,100,true,low,50))return 6;}}
  if(!commit(s,row.index))return 7;points+=row.points;free+=row.points==0;
 }
 if(points!=50||free!=7||totals!=remainingMaterials(State{}))return 8;
 State full=initial;std::array<unsigned,5> inventory=totals;full.unlocked=1;unsigned purchases=0;
 auto buy=[&](unsigned i){auto o=offer(full,i);if(!canBuy(full,o,100,100,true,inventory,50)||!commit(full,i))return false;for(unsigned m=0;m<5;++m)inventory[m]-=o.cost[m];++purchases;return true;};
 for(unsigned i:{25u,27u,26u})if(!buy(i))return 9;
 for(unsigned i=0;i<rankCount;++i)if(i!=AllLife&&isOffer(i))for(unsigned r=0;r<maxima[i];++r)if(!buy(i))return 10;
 if(full.spent!=50||available(full)!=0)return 11;
 for(unsigned r=0;r<4;++r)if(!buy(AllLife))return 12;
 if(purchases!=57||full.ranks!=maxima||inventory!=std::array<unsigned,5>{}||remainingMaterials(full)!=std::array<unsigned,5>{}||!valid(full))return 13;
 if(!near(blastRadius(full),380)||!near(redeployRepairFraction(full),.2f)||!near(recallCooldown(full),16)||!near(buffTime(full,false),35)||!near(buffAmount(full,false),.6f))return 14;
 for(auto scope:{Completion::All,Completion::Towers,Completion::Support,Completion::Tactics,Completion::Unlocks}){auto done=complete(State{},scope);if(!valid(done))return 15;auto again=complete(done,scope);if(std::memcmp(&done,&again,sizeof(done)))return 16;if(scope==Completion::All&&(done.spent!=50||done.ranks!=maxima))return 17;if(scope==Completion::Towers&&done.spent!=32)return 18;if(scope==Completion::Support&&done.spent!=12)return 19;if(scope==Completion::Tactics&&done.spent!=6)return 20;if(scope==Completion::Unlocks&&(done.spent||done.unlocked!=15))return 21;}
 legacy::State old;old.earned=50;old.starter=old.toolClaimed=old.power=1;old.unlocked=15;old.ranks=legacy::maxima;old.spent=50;
 auto migrated=migrateLegacy(old,3);if(!migrated||migrated->spent!=44||available(*migrated)!=6)return 22;
 for(unsigned k=0;k<4;++k){if(!near(profile(*migrated,tttd::TurretKind(k)).range,legacy::profile(old,tttd::TurretKind(k)).range))return 23;}
 for(unsigned i=0;i<22;++i)for(unsigned r=0;r<=legacy::maxima[i];++r){auto partial=old;partial.ranks={};partial.ranks[i]=r;partial.spent=legacy::investment(partial);auto c=migrateLegacy(partial,3);if(!c||c->spent>partial.spent||!valid(*c))return 24;
  if(i==2&&buffAmount(*c,false)+.001f<legacy::buffAmount(partial,false))return 25;
  if(i==3&&buffTime(*c,false)<legacy::buffTime(partial,false))return 26;
  if(i>=6&&(i-6)%4==2&&profile(*c,tttd::TurretKind((i-6)/4)).range+.001f<legacy::profile(partial,tttd::TurretKind((i-6)/4)).range)return 27;
 }
 auto bad=old;--bad.spent;if(migrateLegacy(bad,3))return 28;
 legacy::State v2;v2.earned=50;v2.starter=1;v2.unlocked=3;v2.ranks[1]=4;v2.ranks[8]=3;v2.spent=8;auto c2=migrateLegacy(v2,2);if(!c2||c2->spent!=2||c2->ranks[8]!=2||c2->ranks[1]!=4)return 29;
 legacy::State v1;v1.earned=50;v1.starter=v1.toolClaimed=v1.power=1;v1.unlocked=3;v1.ranks[2]=1;v1.ranks[4]=2;v1.ranks[5]=1;v1.ranks[13]=3;v1.spent=9;if(!migrateLegacy(v1,1))return 30;
 for(unsigned i:{9u,13u,17u,21u,28u})if(isOffer(i)||commit(full,i))return 31;
 auto middle=initial;commit(middle,6);auto remaining=remainingMaterials(middle);auto first=offer(initial,6);for(unsigned m=0;m<5;++m)if(remaining[m]+first.cost[m]!=remainingMaterials(initial)[m])return 32;
 std::cout<<"PASS 57 purchases / 50 points / 7 resource-only; every level, skill, perk and material gate; exact total resources; 5 DEV completion scopes and idempotence; v1/v2/v3 migration without lost effects; six-point refund; tactical values\n";
}
