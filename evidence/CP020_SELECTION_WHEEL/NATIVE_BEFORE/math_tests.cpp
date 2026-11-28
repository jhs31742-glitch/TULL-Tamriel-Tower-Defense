#include <RE/Skyrim.h>
#include "turret_math.hpp"
#include "engine_adapters.hpp"
#include "turret_profiles.hpp"
#include "runtime_policy.hpp"
#include "progression.hpp"
#include "wrench_math.hpp"
#include "collision_abi_tests.hpp"
#include "retirement_clock.hpp"
#include "skill_history.hpp"
#include "placement_hook.hpp"
#include "combat_safety.hpp"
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
struct TestProjectile {
 struct Runtime {float speedMult=1;RE::NiPoint3 linearVelocity{};} data;
 float GetSpeed(){return 1000*data.speedMult;}
 Runtime& GetProjectileRuntimeData(){return data;}
};
RE::BSSoundHandle* expectedSound{};unsigned positioned=0;
bool scalarReceiver(RE::BSSoundHandle* sound,float x,float y,float z){
 ++positioned;return sound==expectedSound&&x==1.25f&&y==-240.5f&&z==73.125f;
}
bool adapterTests(){
 TestProjectile projectile;
 if(!tttd::setLaunchVelocity(&projectile,{0,1800,0})||std::abs(projectile.GetSpeed()-1800)>.01f||projectile.data.linearVelocity.y!=1800)return false;
 if(!tttd::setLaunchVelocity(&projectile,{0,1800,0})||std::abs(projectile.GetSpeed()-1800)>.01f)return false;
 if(tttd::setLaunchVelocity(&projectile,{0,4000,0})||tttd::setLaunchVelocity<TestProjectile>(nullptr,{0,1000,0}))return false;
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
 {
  auto before=tttd::placement::ignoreFriendlyImpact;auto arrowBefore=tttd::placement::originalArrow;auto missileBefore=tttd::placement::original;
  static int arrowCalls=0,missileCalls=0;static bool exact=true,skip=false;
  tttd::placement::originalArrow=+[](RE::ArrowProjectile*,RE::TESObjectREFR*,const RE::NiPoint3& point,const RE::NiPoint3& velocity,RE::hkpCollidable*,std::int32_t a,std::uint32_t b){++arrowCalls;exact&=point.x==1&&velocity.z==6&&a==17&&b==23;};
  tttd::placement::original=+[](RE::MissileProjectile*,RE::TESObjectREFR*,const RE::NiPoint3&,const RE::NiPoint3&,RE::hkpCollidable*,std::int32_t,std::uint32_t){++missileCalls;};
  tttd::placement::ignoreFriendlyImpact=+[](RE::MissileProjectile*,RE::TESObjectREFR*){return skip;};
  tttd::placement::arrowThunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,23);tttd::placement::thunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,23);
  skip=true;tttd::placement::arrowThunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,23);tttd::placement::thunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,23);
  tttd::placement::ignoreFriendlyImpact=before;tttd::placement::originalArrow=arrowBefore;tttd::placement::original=missileBefore;
  if(!exact||arrowCalls!=1||missileCalls!=1)return 80;
  std::unordered_set<std::uint32_t> hostile{42};if(!tttd::blockFriendlyImpact(true,true,42,&hostile,true))return 81;
  TestProjectile rapid;if(!tttd::setLaunchVelocity(&rapid,{0,25000,0},30000)||std::abs(rapid.GetSpeed()-25000)>.1f||rapid.data.linearVelocity.y!=25000)return 82;
 }

 {struct Values {float smith=100,enchant=100;float GetBaseActorValue(RE::ActorValue av){return av==RE::ActorValue::kSmithing?smith:enchant;}float GetActorValue(RE::ActorValue)=delete;};
  struct Actor {Values values;Values* AsActorValueOwner(){return &values;}} actor;
  tttd::SkillHistory history;auto peak=tttd::observeBaseSkills(&actor,history);if(!peak||peak->multiplier!=3)return 70;
  actor.values.smith=actor.values.enchant=15;auto legendary=tttd::observeBaseSkills(&actor,history);if(!legendary||legendary->smithing!=100||legendary->enchanting!=100||legendary->multiplier!=3)return 71;
  auto bytes=std::bit_cast<std::array<std::byte,sizeof(history)>>(history);auto restored=std::bit_cast<tttd::SkillHistory>(bytes);if(!restored.valid()||restored.smithing!=100||restored.enchanting!=100)return 72;
  if(history.observe(-1,100)||history.observe(std::numeric_limits<float>::quiet_NaN(),100)||history.smithing!=100)return 73;
  tttd::SkillHistory fresh;if(!fresh.observe(15,20)||fresh.smithing!=15||fresh.enchanting!=20)return 74;
 }

 {const std::unordered_set<std::uint32_t> hostile{0xAA};
  if(!tttd::blockFriendlyImpact(true,true,0x14,&hostile)||!tttd::blockFriendlyImpact(true,true,0xBB,&hostile)||!tttd::blockFriendlyImpact(true,true,0xAA,nullptr)||tttd::blockFriendlyImpact(true,true,0xAA,&hostile)||tttd::blockFriendlyImpact(false,true,0x14,&hostile)||tttd::blockFriendlyImpact(true,false,0xBB,&hostile))return 53;
 }

 {tttd::RetirementClock clock;using A=tttd::RetirementClock::Action;
  if(clock.advance(1.9f)!=A::None||clock.advance(.11f)!=A::Disable||clock.advance(1.9f)!=A::None||clock.advance(.11f)!=A::Delete||clock.advance(10)!=A::None)return 50;
  tttd::RetirementClock hitch;if(hitch.advance(10)!=A::Disable||hitch.advance(0)!=A::None||hitch.advance(2)!=A::Delete)return 51;
  tttd::RetirementClock invalid;if(invalid.advance(-1)!=A::None||invalid.advance(std::numeric_limits<float>::quiet_NaN())!=A::None||invalid.phase)return 52;
 }

 if(!tttd::collision::test::run())return 60;
 std::cout<<"PASS independent MSVC virtual result-buffer ABI, all four arguments, output/input canaries, relation policy, original exclusions, load gates and 5000 concurrent snapshot cycles\n";

 {using V=RE::NiPoint3;auto early=tttd::sphereEntry(V{0,0,0},V{10,0,0},V{3,0,0},1.f);auto later=tttd::sphereEntry(V{0,0,0},V{10,0,0},V{7,0,0},1.f);
  if(!early||!later||std::abs(*early-.2f)>.0001f||*early>=*later)return 50;
  if(tttd::sphereEntry(V{0,0,0},V{10,0,0},V{4,3,0},1.f)||tttd::sphereEntry(V{0,0,0},V{0,0,0},V{4,0,0},1.f))return 51;
  auto inside=tttd::sphereEntry(V{0,0,0},V{0,0,0},V{0,0,0},1.f);if(!inside||*inside!=0)return 52;
  // A first contact on cooldown consumes the swing and cannot grant a buff to a later contact.
  tttd::growth::State state;tttd::growth::Buff first,last;first.wrenchCD=40;
  const auto selected=(*early<*later)?0:1;if(selected!=0||first.apply(state,false)||last.left!=0)return 53;
  std::cout<<"PASS wrench first-contact sweep, miss/zero-length guards, cooldown first-hit consumption\n";
 }
 if(!tttd::supportsRuntime({1,5,97,0})||!tttd::supportsRuntime({1,6,1170,0})||tttd::supportsRuntime({1,6,640,0}))return 20;
 using namespace tttd::growth;State state;
 if(!valid(state)||capacity(state)!=1||lifetime(state,tttd::TurretKind::Rapid)!=30||durability(state,tttd::TurretKind::Heavy)!=1000)return 21;
 if(!claim(state,true)||!state.power||!state.toolClaimed||state.spent||claim(state,true))return 22;
 if(!claim(state,false)||claim(state,false)||state.unlocked!=1)return 23;
 syncLevel(state,43);syncLevel(state,20);if(state.earned!=43)return 24;syncLevel(state,1000);if(state.earned!=50)return 25;
 if(!commit(state,Capacity)||!commit(state,Capacity)||capacity(state)!=3||commit(state,Capacity))return 26;
 if(!commit(state,AllLife)||lifetime(state,tttd::TurretKind::Heavy)!=35||lifetime(state,tttd::TurretKind::Rapid)!=35)return 27;
 if(!commit(state,AllDurability)||std::abs(durability(state,tttd::TurretKind::Rapid)-385)>.01f||std::abs(durability(state,tttd::TurretKind::Heavy)-1155)>.01f)return 28;
 if(isOffer(9)||isOffer(13)||isOffer(17)||isOffer(21)||isOffer(25)||commit(state,9))return 29;
 if(!commit(state,typeRank(0,Damage))||std::abs(tttd::growth::profile(state,tttd::TurretKind::Rapid).baseDamage-11)>.01f||commit(state,typeRank(1,Damage)))return 30;
 if(!commit(state,22)||!commit(state,typeRank(1,Rate))||tttd::growth::profile(state,tttd::TurretKind::Heavy).shotsPerSecond!=4||std::abs(tauntRange(state)-990)>.01f)return 31;
 if(!commit(state,Repair)||!commit(state,Repair)||!commit(state,Repair)||std::abs(repairFraction(state)-.9f)>.0001f||commit(state,Repair))return 32;
 if(!commit(state,MaintenanceStrength)||!commit(state,MaintenanceTime)||buffAmount(state,false)!=buffAmount(state,true)||buffTime(state,false)!=buffTime(state,true))return 33;
 std::array<std::uint32_t,5> inventory;inventory.fill(10000);auto o=offer(state,MaintenanceStrength);if(!canBuy(state,o,100,100,true,inventory))return 34;inventory[4]=0;if(canBuy(state,o,100,100,true,inventory))return 35;
 State corrupt=state;corrupt.spent++;if(valid(corrupt))return 36;corrupt=state;corrupt.ranks[9]=1;corrupt.spent++;if(valid(corrupt))return 37;
 State legacy;legacy.earned=50;legacy.starter=1;legacy.unlocked=3;legacy.toolClaimed=legacy.power=1;legacy.ranks[2]=1;legacy.ranks[4]=2;legacy.ranks[5]=1;legacy.ranks[13]=3;legacy.spent=9;auto converted=migrateV1(legacy);if(!converted||converted->ranks[2]!=2||converted->ranks[3]!=1||converted->ranks[13]||converted->ranks[4]||converted->spent!=4||!valid(*converted))return 38;
 Buff buff;if(!buff.apply(state,false)||buff.wrenchCD!=60||buff.left!=25)return 39;buff.tick(10);if(buff.apply(state,false)||!buff.apply(state,true)||buff.left!=25||buff.wrenchCD!=50)return 40;
 if(!flameActive(0)||!flameActive(2.999f)||flameActive(3)||flameActive(3.49f)||!flameActive(3.5f))return 41;
 std::cout<<"PASS shared-only HP/lifetime; free maintenance entitlement; unified buff; 30/60/90 repair; 5-material gold gate; obsolete-rank rejection/refund; flame3/.5 cycle\n";
 unsigned lobCases=0;
 for(float distance:{80.f,200.f,1000.f,2200.f,2640.f})for(float z:{-100.f,0.f,100.f,300.f}){
  auto arc=tttd::limitedLob(distance,z,980);if(!arc)continue;
  const float x=arc->speed*std::cos(arc->elevation)*arc->time;
  const float height=arc->speed*std::sin(arc->elevation)*arc->time-.5f*980*arc->time*arc->time;
  if(std::abs(x-distance)>.02f||std::abs(height-z)>.05f||arc->elevation<std::numbers::pi_v<float>/4||arc->elevation>std::numbers::pi_v<float>/3)return 42;++lobCases;
 }
 if(lobCases<15||tttd::limitedLob(20,0,980)||tttd::limitedLob(100,1000,980)||tttd::limitedLob(200000,0,980))return 43;
 std::cout<<"PASS progression: point high-water cap 50, initial 1/30, capacity 1/2/3, shared/type isolation, locked/capped/corrupt state guards, independent buff cooldown overwrite; "<<lobCases<<" limited-lob endpoints; SE/AE runtime policy\n";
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
