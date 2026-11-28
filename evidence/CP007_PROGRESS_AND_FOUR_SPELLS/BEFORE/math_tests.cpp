#include <RE/Skyrim.h>
#include "turret_math.hpp"
#include "engine_adapters.hpp"
#include "turret_profiles.hpp"
#include <iostream>
namespace {
struct ValueReceiver {
 unsigned calls=0;float smithing=50,enchanting=75;
 float GetActorValue(RE::ActorValue value){++calls;return value==RE::ActorValue::kSmithing?smithing:enchanting;}
};
struct TestActor {
 ValueReceiver receiver;bool present=true;unsigned accesses=0;
 ValueReceiver* AsActorValueOwner(){++accesses;return present?&receiver:nullptr;}
 float GetActorValue(RE::ActorValue)=delete;
};
RE::BSSoundHandle* expectedSound{};unsigned positioned=0;
bool scalarReceiver(RE::BSSoundHandle* sound,float x,float y,float z){
 ++positioned;return sound==expectedSound&&x==1.25f&&y==-240.5f&&z==73.125f;
}
bool adapterTests(){
 TestActor actor;auto good=tttd::readSkillDamage(&actor);
 if(!good||good->smithing!=50||good->enchanting!=75||good->multiplier!=2.25f||actor.accesses!=1||actor.receiver.calls!=2)return false;
 actor.present=false;if(tttd::readSkillDamage(&actor)||actor.receiver.calls!=2)return false;
 if(tttd::readSkillDamage<TestActor>(nullptr))return false;
 actor.present=true;actor.receiver.smithing=std::numeric_limits<float>::quiet_NaN();if(tttd::readSkillDamage(&actor))return false;
 RE::BSSoundHandle sound;expectedSound=&sound;
 if(!tttd::positionSound(sound,{1.25f,-240.5f,73.125f},scalarReceiver)||positioned!=1)return false;
 if(tttd::positionSound(sound,{0,0,0},nullptr))return false;
 if(tttd::positionSound(sound,{std::numeric_limits<float>::infinity(),0,0},scalarReceiver)||positioned!=1)return false;
 return true;
}
}
int main(){
 if(!adapterTests()){std::cerr<<"Engine adapter contract failure";return 4;}
 for(const auto& p:tttd::profiles){
  if(p.range<=0||p.baseDamage<=0||p.shotsPerSecond<=0)return 5;
  if(p.ready&&(p.spellLocalID==0||p.modelPath.empty()))return 6;
 }
 unsigned cases=0;
 for(int heading=-180;heading<=180;heading+=15)for(int elevation=-15;elevation<=85;elevation+=5)for(int parent=-180;parent<180;parent+=45){
  constexpr float rad=std::numbers::pi_v<float>/180;
  RE::NiPoint3 expected{std::sin(heading*rad)*std::cos(elevation*rad),std::cos(heading*rad)*std::cos(elevation*rad),std::sin(elevation*rad)};
  RE::NiMatrix3 body;body.EulerAnglesToAxesZXY(0,0,parent*rad);
  auto local=body.Transpose()*expected;auto a=tttd::solve(local.x,local.y,local.z);
  RE::NiMatrix3 yaw,pitch,spin;yaw.EulerAnglesToAxesZXY(0,0,a.yaw);pitch.EulerAnglesToAxesZXY(a.pitch,0,0);spin.EulerAnglesToAxesZXY(0,.7f,0);
  auto actual=body*yaw*pitch*spin*RE::NiPoint3{0,1,0};
  if(std::abs(actual.x-expected.x)+std::abs(actual.y-expected.y)+std::abs(actual.z-expected.z)>1e-4){std::cerr<<"Aim mismatch "<<heading<<' '<<elevation<<' '<<parent;return 1;}++cases;
 }
 if(tttd::solve(0,1,100).withinElevation||tttd::solve(0,1,-1).withinElevation)return 2;
 if(tttd::damageMultiplier(0,0)!=1||tttd::damageMultiplier(100,100)!=3||tttd::damageMultiplier(50,75)!=2.25f)return 3;
 unsigned arcs=0;
 for(float d:{1000.f,1500.f,2000.f,2500.f,3000.f})for(float z:{-100.f,0.f,200.f}){
  auto arc=tttd::highArc(d,z,2200,980);if(!arc)return 7;
  const float actualX=2200*std::cos(arc->elevation)*arc->time;
  const float actualZ=2200*std::sin(arc->elevation)*arc->time-.5f*980*arc->time*arc->time;
  if(std::abs(actualX-d)>.02f||std::abs(actualZ-z)>.05f)return 8;++arcs;
 }
 if(tttd::highArc(100000,0,2200,980)||tttd::highArc(100,0,0,980))return 9;
 std::cout<<"PASS "<<arcs<<" ballistic endpoint cases and unreachable target guards\n";
 std::cout<<"PASS "<<cases<<" SE/AE SDK matrix aim cases; elevation limits; skill multipliers; ActorValueOwner receiver and null/NaN guards; scalar audio ABI\n";
}
