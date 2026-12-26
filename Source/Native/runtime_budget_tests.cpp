#include "runtime_budget.hpp"
#include <iostream>
int main(){
 using namespace tttd::budget;
 // Ten seconds with no target: bounded retries, not one scan per frame.
 float retry=0;unsigned scans=0,tracking=0;
 for(unsigned frame=0;frame<1000;++frame){if(scanDue(retry,.01f,false))++scans;++tracking;}
 if(scans<19||scans>21||tracking!=1000)return 1;
 retry=.4f;if(!scanDue(retry,.01f,true)||scanDue(retry,.01f,false))return 2;
 // All active rings share one ray allowance; changing the sampling mix cannot exceed it.
 RayBudget rays;unsigned reserved=0;
 for(unsigned i=0;i<100;++i){unsigned cost=i%2?8:32;if(rays.reserve(cost))reserved+=cost;}
 if(reserved>256||reserved+rays.left!=256||rays.reserve(257))return 3;
 // The actual incremental cache scheduler must visit every point once, in
 // order, while all six rings compete for the same per-tick allowance.
 std::array<unsigned,6> completed{};std::array<std::array<unsigned,65>,6> visited{};
 for(unsigned tick=0;tick<100;++tick){RayBudget shared;for(unsigned j=0;j<6;++j){const auto k=(j+tick)%6;buildSamples(completed[k],bool(k%2),shared,[&](unsigned index){++visited[k][index];});}}
 for(unsigned k=0;k<6;++k){if(completed[k]!=65)return 15;for(auto count:visited[k])if(count!=1)return 16;}
 TauntGate gate;auto first=gate.reserve(100,200,1,0);if(!first||!gate.accepts(*first,100,200,1,1))return 4;
 if(gate.accepts(*first,100,200,1,2.01)||gate.accepts(*first,100,200,2,1)||gate.reserve(100,201,1,5))return 5;
 // A slow VM holds its slot after expiry. Repeated requests do not grow a queue.
 for(unsigned i=1;i<TauntGate::capacity;++i)if(!gate.reserve(100+i,200,1,0))return 6;
 for(unsigned i=0;i<1000;++i)if(gate.reserve(500+i,200,1,100))return 7;
 if(gate.outstanding()!=32)return 8;
 gate.invalidateProxy(200);if(gate.accepts(*first,100,200,1,1))return 9;
 gate.complete(*first);if(gate.outstanding()!=31)return 10;
 auto next=gate.reserve(100,201,2,100);if(!next||*next==*first||!gate.accepts(*next,100,201,2,101))return 11;
 gate.complete(*first);if(!gate.accepts(*next,100,201,2,101))return 12;
 gate.invalidateAll();if(gate.accepts(*next,100,201,2,101))return 13;
 gate.complete(*next);gate.complete(*next);if(gate.outstanding()!=31)return 14;
 std::cout<<"PASS targetless retries, per-tick ray cap, slow VM bound, epoch/retirement invalidation, completion identity\n";
}
