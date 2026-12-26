#include <RE/Skyrim.h>
#include "turret_math.hpp"
#include "ballistic_budget.hpp"
#include "art_pose.hpp"
#include "visual_trail.hpp"
#include "attack_presentation.hpp"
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
#include "placement_policy.hpp"
#include <iostream>
#include "range_overlay.hpp"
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
 struct Runtime {float speedMult=1;RE::NiPoint3 linearVelocity{};float range=600,livingTime=.03f,weaponDamage=0,distanceMoved=20;} data;
 float GetSpeed(){return 1000*data.speedMult;}
 Runtime& GetProjectileRuntimeData(){return data;}
};
RE::BSSoundHandle* expectedSound{};unsigned positioned=0;
bool scalarReceiver(RE::BSSoundHandle* sound,float x,float y,float z){
 ++positioned;return sound==expectedSound&&x==1.25f&&y==-240.5f&&z==73.125f;
}
bool adapterTests(){
 {
  // A recycled FF0048C8 RefID appeared across multiple casts/kinds in CP037.
  // Only repeated contact from the SAME generation and base is a duplicate.
  std::unordered_map<std::uint64_t,bool> impacts;
  if(!impacts.emplace(tttd::placementImpactKey(0x15E001,0x817),true).second)return false;
  if(impacts.emplace(tttd::placementImpactKey(0x15E001,0x817),true).second)return false;
  if(!impacts.emplace(tttd::placementImpactKey(0x16E001,0x817),true).second||!impacts.emplace(tttd::placementImpactKey(0x15E001,0x814),true).second)return false;
  auto radius=tttd::groundRangeRadius(700,420);if(!radius||std::abs(*radius-560)>.001f)return false;
  if(!tttd::inAttackRange(*radius-.05f,0,420,700)||tttd::inAttackRange(*radius+.05f,0,420,700))return false;
  if(tttd::inAttackRange(249,0,0,1250,tttd::mortarMinimumRange)||!tttd::inAttackRange(250,0,0,1250,tttd::mortarMinimumRange)||tttd::inAttackRange(1251,0,0,1250,tttd::mortarMinimumRange))return false;
  for(unsigned kind=0;kind<4;++kind)for(unsigned rank=0;rank<=2;++rank){tttd::growth::State state;state.ranks[tttd::growth::typeRank(kind,tttd::growth::Range)]=rank;auto type=static_cast<tttd::TurretKind>(kind);const float before=tttd::profile(type).range*(1+.15f*rank);if(std::abs(tttd::growth::profile(state,type).range-before-200.f)>.001f)return false;}
  if(tttd::groundRangeRadius(700,701)||tttd::groundRangeRadius(NAN,0)||tttd::inAttackRange(NAN,0,0,700))return false;
  std::cout<<"PASS recycled placement RefID/new-handle admission; same-cast dedup; 3D range/ground footprint and mortar minimum boundary\n";
 }
 {
  // CP037 shot 48: 733.51 units charged after 0.262 s despite about 117 units
  // of physical movement. Preserve the real arc travel, remove only the launch offset.
  const float speed=544.81366f,angle=50.f*std::numbers::pi_v<float>/180.f;
  auto corrected=tttd::initialTravelAccounting(733.5104f,117.f,speed*std::cos(angle),speed*std::sin(angle),980,.26216665f);
  if(!corrected||*corrected<117||*corrected>150)return false;
  if(tttd::initialTravelAccounting(120,117,speed*std::cos(angle),speed*std::sin(angle),980,.26216665f))return false;
  if(tttd::initialTravelAccounting(733,650,speed*std::cos(angle),speed*std::sin(angle),980,.26216665f))return false;
  if(tttd::initialTravelAccounting(NAN,0,100,100,980,.1f)||tttd::initialArcTravel(100,100,0,.1f))return false;
  std::cout<<"PASS observed CP037 first-movement distance offset; retained arc travel; genuine overshoot and invalid-input guards\n";
 }
 {TestProjectile p;p.data.range=641.7954f;p.data.distanceMoved=494.64603f;p.data.livingTime=.32f;
  if(!tttd::restoreFlightState(&p,{0,500,600},1777.3969f,980,7,false)||std::abs(p.data.linearVelocity.z-286.4f)>.01f||p.data.range!=1777.3969f||p.data.distanceMoved!=494.64603f||p.data.livingTime!=.32f)return false;
  if(!tttd::restoreFlightState(&p,{0,25000,0},700,0,49.5f,true)||p.data.weaponDamage!=49.5f||p.data.distanceMoved!=494.64603f)return false;
  if(tttd::restoreFlightState(&p,{0,1000,0},std::numeric_limits<float>::quiet_NaN(),0,7,true))return false;
  std::cout<<"PASS observed CP031 clipped-range regression, post-model gravity, physical damage restoration, retained elapsed time/distance and invalid-input guards\n";
 }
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
 // Dragon-like simultaneous XYZ motion: preserve constant-velocity intercept
 // across ascent, descent and lateral approach. This is math, not flight AI QA.
 {
 unsigned cases=0;
 for(float y:{600.f,1600.f})for(float z:{-300.f,0.f,800.f})for(float vx:{-700.f,0.f,700.f})for(float vy:{-600.f,0.f,600.f})for(float vz:{-500.f,0.f,500.f}){
  RE::NiPoint3 origin{400,y,z},velocity{vx,vy,vz};const float t=tttd::interceptTime(origin,velocity,2500.f);
  const auto point=origin+velocity*t;const float distance=std::sqrt(point.x*point.x+point.y*point.y+point.z*point.z);
  if(t<=0||std::abs(distance-2500.f*t)>.05f)return 160;++cases;
 }
 std::cout<<"PASS "<<cases<<" simultaneous XYZ moving-target intercept cases; unchanged aiming model\n";
 }
 {
  unsigned cases=0;
  for(float yaw:{0.f,.7f,2.4f,-1.9f})for(float pitch:{-.8f,0.f,.4f}){
   RE::NiMatrix3 rotation;rotation.EulerAnglesToAxesZXY(pitch,0,yaw);
   RE::NiPoint3 pivot{120,-90,60},unit{rotation.entry[0][1],rotation.entry[1][1],rotation.entry[2][1]};
   auto muzzle=pivot+unit*90;auto direction=tttd::flameBore(rotation,700.f,RE::NiPoint3{});if(!direction)return 151;
   for(float distance:{0.f,30.f,89.f,90.f,91.f,300.f,700.f}){
    auto target=pivot+unit*distance,old=target-muzzle;
    const float dot=direction->x*unit.x+direction->y*unit.y+direction->z*unit.z;
    if(std::abs(dot-700.f)>.003f)return 152;
    if(distance<89.5f&&old.x*unit.x+old.y*unit.y+old.z*unit.z>=0)return 153;
    ++cases;
   }
  }
  RE::NiMatrix3 invalid;for(auto& row:invalid.entry)for(auto& value:row)value=0;
  if(tttd::flameBore(invalid,700.f,RE::NiPoint3{}))return 154;
  invalid.entry[0][1]=NAN;if(tttd::flameBore(invalid,700.f,RE::NiPoint3{}))return 155;
  RE::NiMatrix3 identity;if(tttd::flameBore(identity,NAN,RE::NiPoint3{})||tttd::flameBore(identity,0.f,RE::NiPoint3{}))return 156;
  std::cout<<"PASS "<<cases<<" close/coincident/distant flame cases: physical bore never reverses; yaw/pitch and invalid guards\n";
 }

 {
  unsigned cases=0;for(float yaw:{0.f,.7f,2.4f,-1.9f})for(float vz:{-900.f,-100.f,0.f,100.f,900.f}){
   const RE::NiPoint3 velocity{500*std::sin(yaw),500*std::cos(yaw),vz};auto frame=tttd::artFlightFrame(velocity);if(!frame)return 101;
   const float speed=std::sqrt(velocity.x*velocity.x+velocity.y*velocity.y+velocity.z*velocity.z);const float wanted[3]{velocity.x/speed,velocity.y/speed,velocity.z/speed};
   for(int r=0;r<3;++r)if(std::abs(frame->entry[r][1]-wanted[r])>.0001f)return 102;
   for(int a=0;a<3;++a)for(int b=0;b<3;++b){float dot=0;for(int r=0;r<3;++r)dot+=frame->entry[r][a]*frame->entry[r][b];if(std::abs(dot-float(a==b))>.0001f)return 103;}++cases;
  }
  if(tttd::artFlightFrame({})||tttd::artFlightFrame({NAN,0,1}))return 104;
  for(RE::NiPoint3 v: {RE::NiPoint3{0,0,10},RE::NiPoint3{0,0,-10},RE::NiPoint3{.0001f,0,10}})if(!tttd::artFlightFrame(v))return 105;
  std::cout<<"PASS "<<cases<<" ascent/apex/descent frames: +Y follows velocity, -Y trail stays behind; vertical and invalid-velocity guards\n";
 }
 {tttd::VisualTrail trail;if(trail.at(0))return 123;
  trail.push({0,0,100},.03f);trail.push({10,0,120},.05f);auto p=trail.at(.04f);
  if(!p||std::abs(p->x-5)>.001f||std::abs(p->z-110)>.001f||trail.at(.02f)||trail.at(.06f))return 124;
  trail.push({1000,0,0},.04f);if(trail.count!=2)return 125;
  for(int i=6;i<100;i++)trail.push({float(i),0,0},i*.01f);
  if(trail.count!=64||trail.at(.1f)||!trail.at(.98f))return 126;
  std::cout<<"PASS meteor trail interpolation, no pre-launch/future particles, monotonic timestamps, bounded history after long flight\n";
 }
 unsigned poseCases=0;
 for(float heading:{0.f,.7f,2.4f})for(float scale:{.75f,1.f,1.7f})for(float movement:{-250.f,0.f,480.f}){
  RE::NiTransform parent,desired;parent.rotate.MakeZRotation(heading);parent.scale=scale;parent.translate={movement,160.f,90.f};
  desired.rotate.MakeXRotation(.4f);desired.scale=1.7f;desired.translate={80.f,-120.f,18.f};
  for(int row=0;row<3;++row)desired.rotate.entry[row][1]*=3.f;
  auto local=tttd::artLocalPose(parent,desired);if(!local)return 120;
  auto composed=parent * *local;
  for(RE::NiPoint3 sample:{RE::NiPoint3{},RE::NiPoint3{0,512,0},RE::NiPoint3{22,0,0}}){auto delta=composed*sample-desired*sample;if(std::sqrt(delta.x*delta.x+delta.y*delta.y+delta.z*delta.z)>.003f)return 121;}
  ++poseCases;
 }
 RE::NiTransform badParent,desired;badParent.scale=0;if(tttd::artLocalPose(badParent,desired))return 122;
 std::cout<<"PASS "<<poseCases<<" actor-attached art world/parent transforms and singular-parent rejection\n";
 // Independently integrate ascending/descending trajectories. A horizontal range
 // alone clips the 1050-unit shot before its full arc completes.
 for(float distance:{350.f,700.f,1050.f,1365.f})for(float height:{-100.f,0.f,300.f}){
  auto arc=tttd::limitedLob(distance,height,980.f);if(!arc)continue;
  double travel=0;for(int k=0;k<1000;++k){double t=arc->time*(k+.5)/1000;travel+=std::hypot(arc->speed*std::cos(arc->elevation),arc->speed*std::sin(arc->elevation)-980*t)*arc->time/1000;}
  if(tttd::lobTravelBudget(distance,*arc,980.f)<travel+64)return 110;
  if(distance==1050&&height==0&&travel<=1050)return 111;
 }

 // Moving-target lead must intersect the projectile sphere, including equal-speed
 // linear cases. Uncatchable or stale long flights must retain unpredicted aim.
 for(auto velocity:{RE::NiPoint3{250,0,0},RE::NiPoint3{0,-300,0},RE::NiPoint3{100,200,75}}){
  RE::NiPoint3 offset{0,1800,100};float time=tttd::interceptTime(offset,velocity,1800);
  auto point=offset+velocity*time;float distance=std::sqrt(point.x*point.x+point.y*point.y+point.z*point.z);
  if(time<=0||std::abs(distance-1800*time)>.02f)return 71;
 }
 if(tttd::interceptTime(RE::NiPoint3{0,1800,0},RE::NiPoint3{0,2000,0},1800)!=0)return 72;
 if(std::abs(tttd::interceptTime(RE::NiPoint3{0,1800,0},RE::NiPoint3{0,-1800,0},1800)-.5f)>.001f)return 73;
 {std::array<float,2>a{-2,.5f},b{2,.5f};if(!tttd::clipRangeLine(a,b)||a[0]!=0||b[0]!=1)return 101;a={-2,-2};b={-1,-1};if(tttd::clipRangeLine(a,b))return 102;a={.5f,-2};b={.5f,2};if(!tttd::clipRangeLine(a,b)||a[1]!=0||b[1]!=1)return 103;}
 {
  auto before=tttd::placement::ignoreFriendlyImpact;auto arrowBefore=tttd::placement::originalArrow;auto missileBefore=tttd::placement::original;
  static int arrowCalls=0,missileCalls=0;static bool exact=true,skip=false;
  auto* expected=reinterpret_cast<tttd::placement::Impact*>(std::uintptr_t{0x12345000});
  tttd::placement::originalArrow=+[](RE::ArrowProjectile*,RE::TESObjectREFR*,const RE::NiPoint3& point,const RE::NiPoint3& velocity,RE::hkpCollidable*,std::int32_t a,bool b)->tttd::placement::Impact*{++arrowCalls;exact&=point.x==1&&velocity.z==6&&a==17&&b;return reinterpret_cast<tttd::placement::Impact*>(std::uintptr_t{0x12345000});};
  tttd::placement::original=+[](RE::MissileProjectile*,RE::TESObjectREFR*,const RE::NiPoint3&,const RE::NiPoint3&,RE::hkpCollidable*,std::int32_t,bool)->tttd::placement::Impact*{++missileCalls;return reinterpret_cast<tttd::placement::Impact*>(std::uintptr_t{0x12345000});};
  tttd::placement::ignoreFriendlyImpact=+[](RE::MissileProjectile*,RE::TESObjectREFR*){return skip;};
  if(tttd::placement::arrowThunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,true)!=expected||tttd::placement::thunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,true)!=expected)return 83;
  skip=true;if(tttd::placement::arrowThunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,true)||tttd::placement::thunk(nullptr,nullptr,{1,2,3},{4,5,6},nullptr,17,true))return 84;
  tttd::placement::ignoreFriendlyImpact=before;tttd::placement::originalArrow=arrowBefore;tttd::placement::original=missileBefore;
  if(!exact||arrowCalls!=1||missileCalls!=1)return 80;
  std::unordered_set<std::uint32_t> hostile{42};if(!tttd::blockFriendlyImpact(true,true,42,&hostile,true))return 81;
  TestProjectile rapid;if(!tttd::setLaunchVelocity(&rapid,{0,25000,0},30000)||std::abs(rapid.GetSpeed()-25000)>.1f||rapid.data.linearVelocity.y!=25000)return 82;
 }
 {
  // Compact mixed ally/enemy/environment contacts before BE's engine damage path.
  int hits[]{1,2,3,4};const auto kept=tttd::placement::compactContacts(hits,4,[](int v){return v==1||v==3;});
  if(kept!=2||hits[0]!=2||hits[1]!=4)return 85;
  if(tttd::placement::compactContacts(hits,kept,[](int){return true;})!=0)return 86;
  if(tttd::placement::contactsThunk(nullptr,nullptr,+[](RE::MissileProjectile*,RE::hkpAllCdPointCollector*){return false;}))return 87;
  if(!tttd::placement::contactsThunk(nullptr,nullptr,+[](RE::MissileProjectile*,RE::hkpAllCdPointCollector*){return true;}))return 88;
 }
 {
  for(auto name:{"resistWidget","goldWidget","weightWidget","lvlWidget","shoutWidget","playtimeWidget","gametimeWidget","equipWidget_STB","HitMarker","BTPS Ovelay Menu","PrismaUI_FocusMenu"})if(tttd::blocksWheel(name,0xffffffff))return 89;
  if(tttd::blocksWheel("thirdPartyPassiveHud",(1u<<1)|(1u<<8)|(1u<<11)))return 90;
  for(auto name:{"Console","MagicMenu","InventoryMenu","FavoritesMenu","Dialogue Menu","TweenMenu"})if(!tttd::blocksWheel(name,0))return 91;
  if(!tttd::blocksWheel("thirdPartyInteractiveMenu",1u<<3))return 92;
  std::array<tttd::PlacementSlot,3> slots{{{true,9},{true,3},{true,5}}};auto plan=tttd::planPlacement(slots,3);
  if(!plan.replacing||plan.index!=1)return 93;
  // Twenty replacements must cycle through oldest installation serials, never remaining life.
  for(unsigned serial=10;serial<30;++serial){auto p=tttd::planPlacement(slots,3);for(auto s:slots)if(s.serial<slots[p.index].serial)return 94;slots[p.index].serial=serial;}
  slots[1].live=false;plan=tttd::planPlacement(slots,3);if(plan.replacing||plan.index!=1)return 95;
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
 if(!valid(state)||capacity(state)!=1||lifetime(state,tttd::TurretKind::Rapid)!=30||durability(state,tttd::TurretKind::Heavy)!=1200)return 21;
 if(!claim(state,true)||!state.power||!state.toolClaimed||state.spent||claim(state,true))return 22;
 if(!claim(state,false)||claim(state,false)||state.unlocked!=1)return 23;
 syncLevel(state,43);syncLevel(state,20);if(state.earned!=43)return 24;syncLevel(state,1000);if(state.earned!=50)return 25;
 if(!commit(state,Capacity)||!commit(state,Capacity)||capacity(state)!=3||commit(state,Capacity))return 26;
 if(!commit(state,AllLife)||lifetime(state,tttd::TurretKind::Heavy)!=35||lifetime(state,tttd::TurretKind::Rapid)!=35)return 27;
 if(!commit(state,AllDurability)||std::abs(durability(state,tttd::TurretKind::Rapid)-385)>.01f||std::abs(durability(state,tttd::TurretKind::Heavy)-1375)>.01f)return 28;
 if(isOffer(9)||isOffer(13)||isOffer(17)||isOffer(21)||isOffer(28)||commit(state,9))return 29;
 if(!commit(state,typeRank(0,Damage))||std::abs(tttd::growth::profile(state,tttd::TurretKind::Rapid).baseDamage-(40.f/6.f*1.1f))>.01f||commit(state,typeRank(1,Damage)))return 30;
 if(!commit(state,25)||!commit(state,typeRank(1,Rate))||tttd::growth::profile(state,tttd::TurretKind::Heavy).shotsPerSecond!=4||std::abs(tauntRange(state)-990)>.01f)return 31;
 if(!commit(state,Repair)||!commit(state,Repair)||!commit(state,Repair)||std::abs(repairFraction(state)-1.f)>.0001f||commit(state,Repair))return 32;
 if(!commit(state,MaintenanceStrength)||!commit(state,MaintenanceTime)||buffAmount(state,false)!=buffAmount(state,true)||buffTime(state,false)!=buffTime(state,true))return 33;
 std::array<std::uint32_t,5> inventory;inventory.fill(10000);auto o=offer(state,MaintenanceStrength);if(!canBuy(state,o,100,100,true,inventory))return 34;inventory[4]=0;if(canBuy(state,o,100,100,true,inventory))return 35;
 State corrupt=state;corrupt.spent++;if(valid(corrupt))return 36;corrupt=state;corrupt.ranks[9]=1;corrupt.spent++;if(valid(corrupt))return 37;
 legacy::State legacy;legacy.earned=50;legacy.starter=1;legacy.unlocked=3;legacy.toolClaimed=legacy.power=1;legacy.ranks[2]=1;legacy.ranks[4]=2;legacy.ranks[5]=1;legacy.ranks[13]=3;legacy.spent=9;auto converted=migrateLegacy(legacy,1);if(!converted||converted->ranks[2]!=2||converted->ranks[3]!=1||converted->ranks[13]||converted->ranks[4]||converted->spent!=3||!valid(*converted))return 38;
 {
  State full;claim(full,false);claim(full,true);syncLevel(full,50);std::array<std::uint32_t,5> materials;materials.fill(100000);
  auto buy=[&](unsigned index){auto o=offer(full,index);if(!canBuy(full,o,100,100,true,materials)||!commit(full,index))return false;for(unsigned m=0;m<5;++m)materials[m]-=o.cost[m];return true;};
  for(unsigned i:{25u,27u,26u})if(!buy(i))return 96;
  for(unsigned i=0;i<rankCount;++i)if(i!=AllLife&&isOffer(i))for(unsigned rank=0;rank<maxima[i];++rank)if(!buy(i))return 97;
  if(full.spent!=50||available(full)!=0)return 98;
  for(unsigned rank=0;rank<4;++rank)if(!buy(AllLife))return 99; // resource-only stages still buyable with 0 points
  if(full.ranks!=maxima||full.unlocked!=15||full.spent!=50||!valid(full)||fullInvestmentCost!=50)return 100;
  if(std::abs(tttd::growth::profile(full,tttd::TurretKind::LongRange).range-2670.f)>.01f)return 112;
  legacy::State old;old.earned=50;old.starter=old.toolClaimed=old.power=1;old.unlocked=15;old.ranks=legacy::maxima;old.spent=50;
  auto migrated=migrateLegacy(old,3);if(!migrated||migrated->spent!=44||available(*migrated)!=6)return 102;
  auto corrupt=old;--corrupt.spent;if(migrateLegacy(corrupt,3))return 103;
  State resource;claim(resource,false);auto free=offer(resource,25);if(!canBuy(resource,free,100,100,true,materials)||free.points)return 104;
  materials.fill(0);if(canBuy(resource,free,100,100,true,materials))return 105;
  std::cout<<"PASS all 57 purchase stages cost exactly 50 points; zero-point resource gates; v1/v2 refunds preserve every rank and unlock; corrupt ledger rejected\n";
 }
 Buff buff;if(!buff.apply(state,false)||buff.wrenchCD!=60||buff.left!=30)return 39;buff.tick(10);if(buff.apply(state,false)||!buff.apply(state,true)||buff.left!=30||buff.wrenchCD!=50)return 40;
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
 for(bool cold:{false,true})for(float distance:{10.f,700.f,1538.f}){
  auto start=tttd::pulsePose(distance,0,.12f,cold),end=tttd::pulsePose(distance,.12f,.12f,cold);
  if(start.travel!=0||start.length>(cold?70.f:22.f)||std::abs(end.travel+end.length-distance)>.001f||tttd::pulsePose(distance,.13f,.12f,cold).opacity!=0)return 40;
 }
 if(tttd::pulsePose(100,0,0,false).length!=0||tttd::pulsePose(NAN,0,.1f,true).length!=0)return 41;
 std::cout<<"PASS short moving pulse length/endpoint/lifetime regression; no full-distance beam\n";
 std::cout<<"PASS "<<arcs<<" ballistic endpoint cases and unreachable target guards\n";
 std::cout<<"PASS "<<cases<<" SE/AE SDK matrix aim cases; elevation limits; skill multipliers; ActorValueOwner receiver and null/NaN guards; scalar audio ABI\n";
}


