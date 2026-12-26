#include "../Native/progression.hpp"
#include <iostream>
int main(){
 using namespace tttd::growth;State base{};base.earned=50;base.starter=base.toolClaimed=base.power=1;base.unlocked=15;
 State full=base;full.ranks=maxima;full.spent=investment(full);
 std::cout<<"{\"sourceVersion\":\"0.6.25-cp076\",\"pointCap\":"<<pointCap<<",\"fullPointCost\":"<<fullInvestmentCost<<",\"mortarMinimumRange\":"<<tttd::mortarMinimumRange<<",\"profiles\":[";
 for(unsigned k=0;k<4;++k){if(k)std::cout<<',';auto kind=static_cast<tttd::TurretKind>(k);auto p=profile(base,kind),m=profile(full,kind);
  std::cout<<"{\"kind\":"<<k<<",\"id\":\""<<p.name<<"\",\"baseDamage\":"<<p.baseDamage<<",\"rate\":"<<p.shotsPerSecond<<",\"range\":"<<p.range<<",\"health\":"<<durability(base,kind)<<",\"maxDamage\":"<<m.baseDamage<<",\"maxRate\":"<<m.shotsPerSecond<<",\"maxRange\":"<<m.range<<",\"maxHealth\":"<<durability(full,kind)<<"}";
 }
 std::cout<<"],\"upgrades\":[";bool comma=false;std::array<unsigned,5> totals{};unsigned purchases=0;
 for(unsigned i=0;i<offerCount;++i){if(!isOffer(i))continue;auto first=offer(base,i);if(comma)std::cout<<',';comma=true;
  std::cout<<"{\"id\":\""<<first.id<<"\",\"label\":\""<<first.label<<"\",\"pointsPerRank\":"<<first.points<<",\"stages\":[";
  for(unsigned j=0;j<first.max;++j){auto state=base;if(i<rankCount)state.ranks[i]=j;else state.unlocked&=~(1u<<(i-unlockFirst+1));auto o=offer(state,i);if(j)std::cout<<',';
   std::cout<<"{\"rank\":"<<j+1<<",\"sum\":"<<o.needs.sum<<",\"smith\":"<<o.needs.smith<<",\"enchant\":"<<o.needs.enchant<<",\"perk\":"<<o.needs.perk<<",\"perk2\":"<<o.needs.perk2<<",\"alternative\":"<<o.needs.alternative<<",\"level\":"<<o.needs.level<<",\"cost\":[";
   for(unsigned m=0;m<5;++m){if(m)std::cout<<',';std::cout<<o.cost[m];totals[m]+=o.cost[m];}std::cout<<"]}";++purchases;
  }std::cout<<"]}";
 }
 std::cout<<"],\"totalPurchases\":"<<purchases<<",\"totalMaterials\":[";for(unsigned m=0;m<5;++m){if(m)std::cout<<',';std::cout<<totals[m];}std::cout<<"]}";
}


