#include "combat_policy.hpp"
#include "turret_math.hpp"
#include <iostream>
int main(){
 using namespace tttd::combat;
 float lost=0;for(int i=0;i<7;++i)if(!retain(true,false,lost,.1f))return 1;
 if(retain(true,false,lost,.1f)||retain(false,true,lost,.01f))return 2;
 if(!retain(true,true,lost,.01f)||lost!=0)return 3;
 if(tolerance(150,10)!=.035f||tolerance(600,300)<.1f||tolerance(600,300)>.12f)return 4;
 bool started=false;float remaining=0;
 for(int frame=0;frame<100;++frame)charge(started,remaining,0,.01f);
 if(!started||remaining!=0)return 5; // no alignment parameter can restart this charge
 for(float x:{250.f,500.f,1500.f})for(float z:{-100.f,0.f,100.f}){
  auto high=tttd::limitedLob(x,z,980),low=tttd::coveredLob(x,z,980);if(!high||!low)return 6;
  auto end=low->speed*std::sin(low->elevation)*low->time-.5f*980*low->time*low->time;
  if(std::abs(end-z)>.02f||low->elevation>=high->elevation)return 7;
 }
 if(tttd::coveredLob(0,100,980)||tttd::coveredLob(250,1000,980))return 8;
 std::cout<<"PASS transient LOS grace/death, target-size alignment, non-restarting charge, lower-arc endpoint and unreachable guards\n";
}
