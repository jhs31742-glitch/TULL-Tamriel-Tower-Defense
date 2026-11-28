#include "flame_visual_math.hpp"
#include <RE/Skyrim.h>
#include <SKSE/SKSE.h>
#include <spdlog/sinks/basic_file_sink.h>
#include <atomic>
#include <chrono>
#include <mutex>
#include <thread>
#include <numbers>
#include <charconv>
#include <fstream>
#include <unordered_set>
#include "PrismaUI_API.h"
#include "turret_math.hpp"
#include "engine_adapters.hpp"
#include "turret_profiles.hpp"
#include "placement_hook.hpp"
#include "ballistic_budget.hpp"
#include "art_pose.hpp"
#include "visual_trail.hpp"
#include "attack_presentation.hpp"
#include "runtime_policy.hpp"
#include "progression.hpp"
#include "core_forms.hpp"
#include "wrench_math.hpp"
#include "collision_runtime.hpp"
#include "retirement_clock.hpp"
#include "combat_safety.hpp"
#include "skill_history.hpp"
#include "placement_policy.hpp"
#include "range_overlay.hpp"
#include "hologram_layout.hpp"

namespace {
#include "panel_settings.inl"
using Clock=std::chrono::steady_clock;
constexpr float pi=std::numbers::pi_v<float>;
constexpr char plugin[]="TULL Tamriel Tower Defense.esp";
std::atomic_uint64_t epoch{1};
std::atomic_bool ready{false},pending{false},dom{false},uiPending{false};
std::mutex publishedLock,uiLock;
struct Published { RE::FormID id{}; float remaining{}; };
std::array<Published,3> published{};
struct Slot {
 tttd::TurretKind kind=tttd::TurretKind::Rapid;
 RE::ObjectRefHandle turret; RE::ActorHandle target,proxy;
 float chargeTime{};bool charged{};float maxHealth{},lastHealth{},proxyWait{},boundaryTick{},flamePhase{},tauntTick{};bool proxyPending{},proxyFiltered{},flameAudio{};RE::BSSoundHandle flameSound;
 bool owned{};float modelWait{};
 tttd::growth::Buff buff;
 float left{},total{},yaw{},pitch{},spin{},speed{},recoil{},scan{},cooldown{};
 unsigned shot{},flashBarrel{};float flash{};bool fireProbeLogged{};std::uint64_t serial{};
 RE::ActorHandle motionTarget;RE::NiPoint3 previousTargetPosition{},targetVelocity{};bool motionSampled{};
};
std::array<Slot,3> slots{};
std::uint64_t serial=0;
#if TTTD_DEVELOPER_FEATURES
std::optional<std::pair<float,float>> skillBackup;
#endif
std::array<RE::SpellItem*,4> bullets{};std::array<RE::BGSProjectile*,4> shotProjectiles{};
std::array<float,4> bulletMagnitudes{9,60,75,100};
std::array<RE::TESObjectACTI*,4> turretBases{};
RE::BGSSoundDescriptorForm* sound{};std::array<RE::BGSSoundDescriptorForm*,4> shotSounds{};RE::BGSArtObject* frostChargeArt{};RE::TESNPC* proxyBase{};RE::SpellItem* flameDamage{};RE::BGSProjectile* rapidProjectile{};RE::TESAmmo* rapidAmmo{};RE::TESObjectWEAP* rapidWeapon{};
struct ProjectileProbe {RE::ProjectileHandle handle;float age{};tttd::TurretKind kind;};
std::vector<ProjectileProbe> projectileProbes;
void tickProjectileProbes(float dt){
 for(auto& probe:projectileProbes){probe.age+=dt;auto ref=probe.handle.get();if(!ref){probe.age=2;continue;}
  if(auto* node=ref->Get3D()){const bool culled=node->GetAppCulled();node->SetAppCulled(false);SKSE::log::info("PROJECTILE_MODEL kind={} loaded=true culled={} transparency={} model={}",static_cast<unsigned>(probe.kind),culled,ref->GetProjectileRuntimeData().transparency,ref->GetProjectileBase()?ref->GetProjectileBase()->GetModel():"none");probe.age=2;}
  else if(probe.age>1.5f)SKSE::log::warn("PROJECTILE_MODEL kind={} loaded=false flags={:08X} queued={} life={} moved={} source={} position=({},{},{})",static_cast<unsigned>(probe.kind),ref->GetProjectileRuntimeData().flags.underlying(),bool(ref->GetProjectileRuntimeData().projectileDBFiles),ref->GetProjectileRuntimeData().livingTime,ref->GetProjectileRuntimeData().distanceMoved,static_cast<unsigned>(ref->GetProjectileRuntimeData().castingSource),ref->GetPositionX(),ref->GetPositionY(),ref->GetPositionZ());
 }
 std::erase_if(projectileProbes,[](const auto& p){return p.age>=1.5f;});
}
bool proxyActor(RE::Actor*);
// Physics impact callbacks read an immutable main-thread hostility snapshot.
std::atomic<std::shared_ptr<const std::unordered_set<RE::FormID>>> hostileTargets;
std::atomic_uint64_t friendlyImpactsSkipped{};
bool ignoreFriendlyProjectile(RE::MissileProjectile* projectile,RE::TESObjectREFR* target){
 if(!projectile||!target||!ready.load(std::memory_order_acquire)||target->GetFormType()!=RE::FormType::ActorCharacter)return false;
 auto* base=projectile->GetProjectileBase();
 if(base&&std::find(tttd::placement::forms.begin(),tttd::placement::forms.end(),base)!=tttd::placement::forms.end()){++friendlyImpactsSkipped;return true;}
 if(!base||std::find(shotProjectiles.begin(),shotProjectiles.end(),base)==shotProjectiles.end())return false;
 auto known=hostileTargets.load(std::memory_order_acquire);const bool blocked=tttd::blockFriendlyImpact(true,true,target->GetFormID(),known.get(),proxyActor(target->As<RE::Actor>()));if(blocked)++friendlyImpactsSkipped;return blocked;
}
bool filterOwnProjectileContacts(RE::MissileProjectile* projectile){
 if(!projectile||!ready.load(std::memory_order_acquire))return false;auto* base=projectile->GetProjectileBase();
 return base&&(std::find(shotProjectiles.begin(),shotProjectiles.end(),base)!=shotProjectiles.end()||std::find(tttd::placement::forms.begin(),tttd::placement::forms.end(),base)!=tttd::placement::forms.end());
}
void updateHostileTargets(RE::PlayerCharacter* player){
 auto known=std::make_shared<std::unordered_set<RE::FormID>>();
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* actor){if(actor&&actor!=player&&!proxyActor(actor)&&!actor->IsPlayerTeammate()&&!actor->IsDead()&&!actor->IsDisabled()&&actor->IsHostileToActor(player))known->insert(actor->GetFormID());return RE::BSContainer::ForEachResult::kContinue;});
 hostileTargets.store(std::move(known),std::memory_order_release);
}
bool proxyActor(RE::Actor*);
PRISMA_UI_API::IVPrismaUI1* prisma{};
PrismaView view{};
std::string uiMessage="[]";
Clock::time_point last=Clock::now();
std::mutex growthLock;
tttd::growth::State growth;tttd::SkillHistory skillHistory;
std::atomic<float> powerCooldown{};
std::atomic_uint32_t debugMask{0};
std::atomic_uint32_t debugCapacity{0};
std::atomic_bool debugPower{false};
std::uint32_t effectiveCapacity(const tttd::growth::State& state){return std::max(tttd::growth::capacity(state),debugCapacity.load());}
std::atomic_bool panelVisible{false};
void closePanel();
std::atomic_bool wheelVisible{false};
unsigned selectedKind{};
void closeWheel(bool restorePanel=false);
void resetSelection();
void wheelContext();
void openWheel(bool editor=false);
void syncProgressNative(RE::StaticFunctionTag*);
std::uint64_t bootstrappedEpoch{};
std::optional<tttd::SkillDamage> trackedSkills(RE::PlayerCharacter* player){std::lock_guard lock(growthLock);return tttd::observeBaseSkills(player,skillHistory);}

tttd::growth::State currentGrowth(){
 std::lock_guard lock(growthLock);
 if(auto* p=RE::PlayerCharacter::GetSingleton()){tttd::growth::syncLevel(growth,p->GetLevel());if(auto* values=p->AsActorValueOwner())skillHistory.observe(values->GetBaseActorValue(RE::ActorValue::kSmithing),values->GetBaseActorValue(RE::ActorValue::kEnchanting));}
 return growth;
}
void saveGrowth(SKSE::SerializationInterface* out){
 std::lock_guard lock(growthLock);
 struct Record{tttd::growth::State state;float powerRemaining;};
 const Record record{growth,powerCooldown.load()};
 if(!out->WriteRecord(0x534B5454,1,skillHistory))SKSE::log::error("SKILL_HISTORY_SAVE failed");
 if(!out->WriteRecord(0x47525454,3,record))SKSE::log::error("GROWTH_SAVE failed");
}
void loadGrowth(SKSE::SerializationInterface* in){
 tttd::growth::State restored;tttd::SkillHistory history;bool found=false,historyFound=false;
 std::uint32_t type,version,length;
 while(in->GetNextRecordInfo(type,version,length)){
  if(type==0x534B5454){tttd::SkillHistory candidate;if(!historyFound&&version==1&&length==sizeof(candidate)&&in->ReadRecordData(candidate)==sizeof(candidate)&&candidate.valid()){history=candidate;historyFound=true;}else SKSE::log::error("SKILL_HISTORY_LOAD rejected version={} length={}",version,length);continue;}
  if(type!=0x47525454)continue;
  struct Record{tttd::growth::State state;float powerRemaining;};Record candidate;
  if(found||(version!=1&&version!=2&&version!=3)||length!=sizeof(candidate)||in->ReadRecordData(candidate)!=sizeof(candidate)||!std::isfinite(candidate.powerRemaining)||candidate.powerRemaining<0||candidate.powerRemaining>60){
   SKSE::log::error("GROWTH_LOAD rejected invalid/duplicate record version={} length={}",version,length);continue;
  }
  if(version==1){auto migrated=tttd::growth::migrateV1(candidate.state);if(!migrated)continue;candidate.state=*migrated;}
  else if(version==2){const auto oldSpent=candidate.state.spent;auto migrated=tttd::growth::migrateV2(candidate.state);if(!migrated){SKSE::log::error("GROWTH_MIGRATE rejected v2 ledger");continue;}candidate.state=*migrated;SKSE::log::info("GROWTH_MIGRATE v2->v3 oldSpent={} newSpent={} refunded={}",oldSpent,candidate.state.spent,oldSpent-candidate.state.spent);}
  if(!tttd::growth::valid(candidate.state))continue;
  restored=candidate.state;powerCooldown=candidate.powerRemaining;found=true;
 }
 std::lock_guard lock(growthLock);growth=restored;skillHistory=history;SKSE::log::info("SKILL_HISTORY_LOAD restored={} smithing={} enchanting={}",historyFound,history.smithing,history.enchanting);
 SKSE::log::info("GROWTH_LOAD restored={} earned={} spent={} capacity={}",found,growth.earned,growth.spent,tttd::growth::capacity(growth));
}
void revertGrowth(SKSE::SerializationInterface*){std::lock_guard lock(growthLock);growth={};skillHistory={};powerCooldown=0;debugMask=0;debugCapacity=0;debugPower=false;}
struct Victim { Clock::time_point shot; float xp; };
std::unordered_map<RE::FormID,Victim> victims;
bool positionSound(RE::BSSoundHandle& handle,const RE::NiPoint3& point) {
 static REL::Relocation<tttd::PositionedSoundFunction> function{REL::RelocationID{66370,67631}};
 return tttd::positionSound(handle,point,function.get());
}
float xp() {
 auto* p=RE::PlayerCharacter::GetSingleton();
 auto* s=p ? p->GetPlayerRuntimeData().skills : nullptr;
 return s && s->data ? s->data->xp : -1.f;
}
float length(RE::NiPoint3 p) { return std::sqrt(p.x*p.x+p.y*p.y+p.z*p.z); }
RE::NiPoint3 aimpoint(RE::Actor* a) {
 if(auto* root=a->Get3D()){for(const char* name:{"NPC Spine2 [Spn2]","NPC Spine1 [Spn1]","NPC COM [COM ]"})if(auto* bone=root->GetObjectByName(name)){auto p=bone->world.translate;if(std::isfinite(p.x)&&std::isfinite(p.y)&&std::isfinite(p.z)&&length(p-a->GetPosition())<2500)return p;}}
 auto p=a->GetPosition(); p.z+=a->TESObjectREFR::GetHeight()*.6f; return p;
}
RE::NiPoint3 targetPoint(RE::Actor* a,const tttd::TurretProfile& profile){
 if(profile.trajectory==tttd::Trajectory::HighArc&&!a->AsActorState()->IsFlying()){auto point=a->GetPosition();point.z+=8;return point;}
 return aimpoint(a);
}
bool ignored(RE::COL_LAYER l) {
 using L=RE::COL_LAYER;
 return l==L::kBiped||l==L::kCharController||l==L::kDeadBip||l==L::kBipedNoCC||l==L::kWater||l==L::kTrigger||l==L::kNonCollidable||l==L::kActorZone||l==L::kProjectileZone;
}
bool rayOne(RE::hkpWorld* w,RE::CFilter filter,float scale,RE::NiPoint3 from,RE::NiPoint3 to) {
 for(int i=0;i<8;i++) {
  auto d=to-from; float dist=length(d); if(dist<1.f)return true;
  RE::hkpWorldRayCastInput input{}; input.from=RE::hkVector4(from.x*scale,from.y*scale,from.z*scale,0); input.to=RE::hkVector4(to.x*scale,to.y*scale,to.z*scale,0); input.enableShapeCollectionFilter=true; input.filterInfo=filter;
  RE::hkpWorldRayCastOutput out{}; w->CastRay(input,out);
  if(!out.HasHit())return true;
  if(!out.rootCollidable || !ignored(out.rootCollidable->GetCollisionLayer()))return false;
  float t=std::clamp(out.hitFraction+2.f/dist,0.f,1.f); if(t>=1)return true; from=from+d*t;
 } return false;
}
bool clear(RE::TESObjectREFR* ref,RE::NiPoint3 from,RE::NiPoint3 to) {
 auto* c=ref->GetParentCell(); auto* b=c ? c->GetbhkWorld():nullptr; auto* w=b ? b->GetWorld1():nullptr;
 auto* p=RE::PlayerCharacter::GetSingleton(); if(!w||!p)return false;
 RE::CFilter filter{}; p->GetCollisionFilterInfo(filter); filter.SetCollisionLayer(RE::COL_LAYER::kCharController);
 RE::BSReadLockGuard lock(b->worldLock); float scale=RE::bhkWorld::GetWorldScale();
 return rayOne(w,filter,scale,from,to)&&rayOne(w,filter,scale,to,from);
}
bool valid(RE::Actor* a,RE::TESObjectREFR* t,const tttd::TurretProfile& profile) {
 auto* p=RE::PlayerCharacter::GetSingleton();
 if(!a||!t||!p)return false;
 auto* ac=a->GetParentCell();auto* tc=t->GetParentCell();
 if(!ac||!tc||(ac!=tc&&(ac->IsInteriorCell()||tc->IsInteriorCell())))return false;
 const auto offset=a->GetPosition()-t->GetPosition();if(!tttd::inAttackRange(offset.x,offset.y,offset.z,profile.range,profile.trajectory==tttd::Trajectory::HighArc?tttd::mortarMinimumRange:0.f))return false;
 return a!=p&&!proxyActor(a)&&!a->IsDead()&&!a->IsDisabled()&&a->Get3D()&&!a->IsChild()&&!a->IsGhost()&&!a->IsPlayerTeammate()&&a->IsHostileToActor(p)&&a->GetWorldspace()==t->GetWorldspace();
}
void quarantineProxy(RE::Actor*,RE::TESObjectREFR* visual=nullptr);
#include "proxy_guard.inl"
#include "combat_runtime.inl"
float approach(float a,float b,float step,bool wrap=false) {
 float d=b-a; if(wrap)d=std::remainder(d,2*pi); return a+std::clamp(d,-step,step);
}
void world(RE::NiAVObject* n) {
 if(!n)return; RE::NiUpdateData u{}; n->UpdateWorldData(&u);
 if(auto* node=n->AsNode())for(auto& c:node->GetChildren())if(c)world(c.get());
 n->UpdateWorldBound();
}
RE::NiCamera* camera(RE::NiAVObject* n) {
 if(!n)return nullptr;
 if(auto* c=netimmerse_cast<RE::NiCamera*>(n))return c;
 if(auto* node=n->AsNode())for(auto& c:node->GetChildren())if(c)if(auto* out=camera(c.get()))return out;
 return nullptr;
}
#include "transport_runtime.inl"
#include "maintenance_a.inl"
#include "art_materials.inl"
#include "charge_surface.inl"
#include "flame_surface.inl"
#include "engine_art_vfx.inl"
#include "blueprint_surface.inl"
#include "hologram_runtime.inl"
void publish() {
 publishProxyInterfaces();
 std::lock_guard lock(publishedLock);
 for(size_t i=0;i<3;i++) { auto t=slots[i].turret.get(); published[i]={t?t->GetFormID():0,slots[i].left}; }
}
// Retire gameplay immediately; let selection/weapon callbacks leave before unloading 3D.
struct RetiredTower {RE::NiPointer<RE::Actor> actor;RE::NiPointer<RE::TESObjectREFR> visual;tttd::RetirementClock clock;unsigned filterKey=64;std::uint64_t generation{};};
std::vector<RetiredTower> retiredTowers;
void quarantineProxy(RE::Actor* actor,RE::TESObjectREFR* visual){
 if(!actor&&!visual)return;
 if(actor)actor->SetActivationBlocked(true);
 if(visual){visual->SetActivationBlocked(true);if(auto* root=visual->Get3D())root->SetAppCulled(true);}
 const unsigned key=actor?tttd::collision::retireCollider(tttd::collision::collidable(actor)):64;
 retiredTowers.push_back({RE::NiPointer<RE::Actor>(actor),RE::NiPointer<RE::TESObjectREFR>(visual),{},key,epoch.load()});
}
void tickRetired(float dt){
 for(auto& entry:retiredTowers){const auto action=entry.clock.advance(dt);
  if(action==tttd::RetirementClock::Action::Disable){if(entry.actor)entry.actor->Disable();if(entry.visual)entry.visual->Disable();if(entry.generation==epoch)tttd::collision::releaseRetired(entry.filterKey);}
  if(action==tttd::RetirementClock::Action::Delete){if(entry.actor)entry.actor->SetDelete(true);if(entry.visual)entry.visual->SetDelete(true);}
 }
 std::erase_if(retiredTowers,[](const auto& entry){return entry.clock.phase>=2;});
}
void retire(Slot& slot){
 approvedVfx::retireOwner(slot.turret);
 tttd::collision::clear();if(slot.flameAudio)slot.flameSound.Stop();auto actor=slot.proxy.get();auto visual=slot.turret.get();
 quarantineProxy(actor.get(),slot.owned?visual.get():nullptr);slot={};
}
std::optional<RE::NiPoint3> groundNear(RE::TESObjectCELL* cell,RE::NiPoint3 point){
 auto* physics=cell?cell->GetbhkWorld():nullptr;auto* world=physics?physics->GetWorld1():nullptr;auto* p=RE::PlayerCharacter::GetSingleton();if(!world||!p)return {};RE::CFilter filter{};p->GetCollisionFilterInfo(filter);filter.SetCollisionLayer(RE::COL_LAYER::kCharController);const float scale=RE::bhkWorld::GetWorldScale();RE::hkpWorldRayCastInput input{};input.from=RE::hkVector4(point.x*scale,point.y*scale,(point.z+96)*scale,0);input.to=RE::hkVector4(point.x*scale,point.y*scale,(point.z-160)*scale,0);input.filterInfo=filter;input.enableShapeCollectionFilter=true;RE::hkpWorldRayCastOutput out{};{RE::BSReadLockGuard lock(physics->worldLock);world->CastRay(input,out);}if(!out.HasHit()||!out.rootCollidable||ignored(out.rootCollidable->GetCollisionLayer()))return {};alignas(16)float normal[4];_mm_storeu_ps(normal,out.normal.quad);if(normal[2]<.7071f)return {};point.z=point.z+96-256*out.hitFraction;return point;
}
tttd::PlacementPlan placementPlan(const tttd::growth::State& progress){
 std::array<tttd::PlacementSlot,3> state{};for(unsigned i=0;i<3;++i)state[i]={bool(slots[i].turret.get())&&slots[i].left>0,slots[i].serial};return tttd::planPlacement(state,effectiveCapacity(progress));
}
std::optional<RE::NiPoint3> adjacentPlacement(RE::TESObjectCELL* cell,RE::NiPoint3 point,RE::PlayerCharacter* player,std::optional<unsigned> replaced={}){
 auto free=[&](RE::NiPoint3 candidate){for(unsigned i=0;i<3;++i){if(replaced&&*replaced==i)continue;auto& slot=slots[i];auto ref=slot.turret.get();if(ref&&slot.left>0&&std::hypot(ref->GetPositionX()-candidate.x,ref->GetPositionY()-candidate.y)<112)return false;}return true;};
 if(free(point))return point;for(float offset:{118.f,-118.f}){auto candidate=point;candidate.x+=std::cos(player->GetAngleZ())*offset;candidate.y-=std::sin(player->GetAngleZ())*offset;auto grounded=groundNear(cell,candidate);if(grounded&&free(*grounded)&&clear(player,point+RE::NiPoint3{0,0,50},*grounded+RE::NiPoint3{0,0,50}))return grounded;}return {};
}
#include "placement_preview.inl"
bool wheelBlockedContext();
#include "range_overlay.inl"
void deploy(tttd::TurretKind kind,RE::NiPoint3 point,RE::FormID cellID){
 if(!tttd::collision::original.load(std::memory_order_acquire)){SKSE::log::error("DEPLOY_REJECT collision filter unavailable");return;}auto* player=RE::PlayerCharacter::GetSingleton();auto index=static_cast<std::size_t>(kind);
 const auto progress=currentGrowth();
 if(!((progress.unlocked|debugMask.load())&(1u<<index))){SKSE::log::info("DEPLOY_REJECT locked kind={}",index);return;}
 // CP030: no eager retries of the failed CP026 asset set.
 auto* cell=RE::TESForm::LookupByID<RE::TESObjectCELL>(cellID);
 if(!player||player->IsDead()||!player->Get3D()||!cell||!cell->IsAttached()||!turretBases[index]||length(point-player->GetPosition())>6500)return;
 if(cell->IsInteriorCell()&&cell!=player->GetParentCell())return;
 const auto plan=placementPlan(progress);auto it=slots.begin()+plan.index;
 auto adjacent=adjacentPlacement(cell,point,player,plan.replacing?std::optional<unsigned>(plan.index):std::nullopt);if(!adjacent){SKSE::log::info("DEPLOY_REJECT no adjacent ground replacing={} slot={}",plan.replacing,plan.index);return;}point=*adjacent;
 // Verify allocation before retiring the oldest live installation. A refreshed life does not change its age.
 auto placed=player->PlaceObjectAtMe(turretBases[index],false);if(!placed){SKSE::log::error("DEPLOY_REJECT allocation failed; previous tower preserved");return;}
 // PlaceObjectAtMe already allocates a dynamic reference and a registered handle.
 // Keep that identity for the lifetime of the tower; do not re-mark its form temporary.
 placed->SetActivationBlocked(true);placed->SetCollision(false);placed->SetScale(.75f);
 placed->SetAngle({0,0,player->GetAngleZ()});placed->SetPosition(point);placed->Update3DPosition(true);
 if(plan.replacing){auto previous=it->turret.get();SKSE::log::info("DEPLOY_REPLACE slot={} old={:08X} serial={} remaining={}",plan.index,previous?previous->GetFormID():0,it->serial,it->left);}retire(*it);
 it->turret=placed->CreateRefHandle();it->owned=true;it->kind=kind;it->total=it->left=tttd::growth::lifetime(progress,kind);it->serial=++serial;
 if(!setupProxy(*it,player)){SKSE::log::error("DEPLOY_REJECT combat proxy failed");retire(*it);publish();return;}
 it->pitch=kind==tttd::TurretKind::Howitzer?-pi*50/180:0;publish();
 SKSE::log::info("DEPLOYED kind={} ref={:08X} point=({},{},{})",index,placed->GetFormID(),point.x,point.y,point.z);
}
float gravity(RE::TESObjectREFR* ref){
 auto* cell=ref->GetParentCell();auto* physics=cell?cell->GetbhkWorld():nullptr;auto* w=physics?physics->GetWorld1():nullptr;if(!w)return 980.f;
 alignas(16)float v[4];{RE::BSReadLockGuard guard(physics->worldLock);_mm_storeu_ps(v,w->gravity.quad);}
 const float result=std::abs(v[2])/RE::bhkWorld::GetWorldScale();return std::isfinite(result)&&result>1?result:980.f;
}
bool arcClear(RE::TESObjectREFR* ref,RE::NiPoint3 from,RE::NiPoint3 velocity,float g,float time){
 auto prior=from;for(int i=1;i<=16;i++){float t=time*i/16;auto next=from+velocity*t;next.z-=.5f*g*t*t;if(!clear(ref,prior,next))return false;prior=next;}return true;
}
#include "moving_target.inl"
#include "wrench_runtime.inl"
void sendUI(std::string payload) {
 {std::lock_guard lock(uiLock);uiMessage=std::move(payload);}
 if(!prisma||!dom||uiPending.exchange(true))return;
 SKSE::GetTaskInterface()->AddUITask([] {
  std::string text;{std::lock_guard lock(uiLock);text=uiMessage;}
  if(prisma&&view&&dom)prisma->InteropCall(view,"TTTDUpdate",text.c_str());
  uiPending=false;
 });
}
void reset(bool resume) {
 tttd::collision::suspend();hostileTargets.store({});
 closeWheel();closePanel();
 ready=false;const auto next=++epoch;
 {std::lock_guard lock(publishedLock);published={};}
 sendUI("[]");
 SKSE::GetTaskInterface()->AddTask([next,resume]{
  if(next!=epoch)return;resetSelection();for(auto& slot:slots)retire(slot);wrenchSwing={};wrenchDamageWindow=false;debugMask=0;debugCapacity=0;debugPower=false;
#if TTTD_DEVELOPER_FEATURES
  skillBackup.reset();
#endif
  tttd::placement::clear();approvedVfx::clear();installationHologram::clear();transport::clear();projectileProbes.clear();tttd::trace::clear();victims.clear();tauntRequests.clear();serial=0;publish();last=Clock::now();if(resume)tttd::collision::resume();ready=resume;SKSE::log::info("WORLD_RESET epoch={} resumed={} collisionActive=false",next,resume);
 });
}
void pollPanelEscape(){static bool held=false;const bool down=(::GetAsyncKeyState(VK_ESCAPE)&0x8000)!=0;DWORD process{};::GetWindowThreadProcessId(::GetForegroundWindow(),&process);if((panelVisible||wheelVisible)&&down&&!held&&process==::GetCurrentProcessId()){auto generation=epoch.load();SKSE::GetTaskInterface()->AddUITask([generation]{if(generation!=epoch)return;if(wheelVisible)closeWheel(true);else if(panelVisible)closePanel();SKSE::log::info("PANEL_ESCAPE native UI-task fallback");});}held=down;}
struct TickTiming {
 Clock::time_point start=Clock::now();
 ~TickTiming(){const float milliseconds=std::chrono::duration<float,std::milli>(Clock::now()-start).count();static auto reported=Clock::now();if(milliseconds>8&&Clock::now()-reported>std::chrono::seconds(2)){SKSE::log::info("TICK_COST milliseconds={}",milliseconds);reported=Clock::now();}}
};
void tick() {
 TickTiming timing;
 auto now=Clock::now();float elapsed=std::chrono::duration<float>(now-last).count();float dt=std::min(elapsed,.1f);last=now;
 auto* ui=RE::UI::GetSingleton(); auto* p=RE::PlayerCharacter::GetSingleton();
 wheelContext();
 const bool paused=ui&&ui->GameIsPaused();static bool wasPaused=false;
 if(paused!=wasPaused){SKSE::log::info("TICK_PAUSE paused={} panel={}",paused,panelVisible.load());wasPaused=paused;}
 if(elapsed>.25f)SKSE::log::info("TICK_GAP elapsed={} paused={} uiPending={}",elapsed,paused,uiPending.load());
 if(!p||!ui||paused){installationHologram::tick(p,dt,false);sendUI("[]");return;}
 const auto progress=currentGrowth();
 if(p->IsDead()||!p->Get3D()||!p->GetParentCell()){installationHologram::clear();for(auto& slot:slots)retire(slot);publish();sendUI("[]");return;}
 if(bootstrappedEpoch!=epoch){
  if(auto* panel=RE::TESDataHandler::GetSingleton()->LookupForm<RE::SpellItem>(tttd::forms::panelPower,plugin)){
   if(!p->HasSpell(panel))p->AddSpell(panel);syncProgressNative(nullptr);bootstrappedEpoch=epoch;
   SKSE::log::info("CORE_BOOTSTRAP workshop={} level={} capacity={}",p->HasSpell(panel),p->GetLevel(),effectiveCapacity(progress));
  }
 }
 transport::tick(elapsed);tickProjectileProbes(elapsed);tttd::trace::tick(elapsed);tickTaunts(elapsed);updateHostileTargets(p);tickRetired(elapsed);tickWrench(p,dt);
 auto* pc=RE::PlayerCamera::GetSingleton();auto* cam=pc?camera(pc->cameraRoot.get()):nullptr;approvedVfx::tick(dt,cam);installationHologram::tick(p,dt,true);
 std::string markers="[";
 for(size_t idx=0;idx<slots.size();idx++) {
  auto& s=slots[idx];auto t=s.turret.get();const auto profile=tttd::growth::profile(progress,s.kind);auto* bullet=bullets[static_cast<std::size_t>(s.kind)];
  if(!t)continue;
  if(t->IsDisabled()||!t->GetParentCell()||(t->GetParentCell()!=p->GetParentCell()&&(t->GetParentCell()->IsInteriorCell()||p->GetParentCell()->IsInteriorCell()))||t->GetWorldspace()!=p->GetWorldspace()){retire(s);continue;}
  if(s.owned&&!tickProxy(s,p,progress,elapsed)){SKSE::log::info("TURRET_DESTROYED ref={:08X}",t->GetFormID());retire(s);continue;}
  s.left=std::max(0.f,s.left-elapsed);if(s.left<=0){retire(s);continue;}
  s.buff.tick(elapsed);
  if(!t->Get3D()){s.modelWait+=elapsed;if(s.modelWait>5)retire(s);continue;}
  s.modelWait=0;
  if(s.kind==tttd::TurretKind::Heavy)tickFlameTaunt(s,progress,dt);
  auto* root=t->Get3D();auto* yaw=root->GetObjectByName("HTYaw");auto* pitch=root->GetObjectByName("HTPitch");auto* spin=root->GetObjectByName("HTBarrelSpin");auto* recoil=root->GetObjectByName("HTRecoil");
  if(auto* aura=root->GetObjectByName("HTBuffAura")){aura->local.scale=.001f;world(aura);}approvedVfx::buff(s,static_cast<unsigned>(idx),dt);
  if(!yaw||!pitch||!spin||!recoil||!yaw->parent){s.left=0;SKSE::log::error("Missing articulation nodes");continue;}
  s.spin=std::remainder(s.spin+s.speed*dt,2*pi);
  spin->local.rotate.EulerAnglesToAxesZXY(0,s.spin,0);
  world(yaw);root->UpdateWorldBound();
  s.scan-=dt;s.cooldown-=dt;s.flash=std::max(0.f,s.flash-dt);
  auto a=s.target.get();
  if(!valid(a.get(),t.get(),profile)){s.target={};a.reset();s.scan=0;}
  if(s.scan<=0) {
   s.scan=.5f;RE::Actor* best=nullptr;float distance=profile.range;
   auto origin=pitch->world.translate;
   if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* candidate){
    if(valid(candidate,t.get(),profile)) {auto delta=targetPoint(candidate,profile)-origin;float elevation=std::atan2(delta.z,std::hypot(delta.x,delta.y));float d=length(candidate->GetPosition()-t->GetPosition());bool available=profile.trajectory==tttd::Trajectory::HighArc?bool(tttd::limitedLob(std::hypot(delta.x,delta.y),delta.z,gravity(t.get()))):(elevation>=-pi/12&&elevation<=pi*85/180&&clear(t.get(),origin,targetPoint(candidate,profile)));if(d<distance&&available){best=candidate;distance=d;}}
    return RE::BSContainer::ForEachResult::kContinue;
   });
   auto next=best?best->GetHandle():RE::ActorHandle{};
   if(next!=s.target)SKSE::log::info("TARGET turret={:08X} actor={:08X} turretPtr={} actorPtr={}",t->GetFormID(),best?best->GetFormID():0,static_cast<void*>(t.get()),static_cast<void*>(best));
   s.target=next;a=s.target.get();
  }
  sampleTargetMotion(s,a.get(),elapsed);
  bool firing=false;if(!a){s.flamePhase=0;s.charged=false;}
  if(a&&valid(a.get(),t.get(),profile)) {
   const float g=profile.trajectory==tttd::Trajectory::HighArc?gravity(t.get()):0;
   const auto predicted=predictedTarget(s,a.get(),profile,pitch->world.translate,g);
   auto delta=predicted-pitch->world.translate;
   auto local=yaw->parent->world.rotate.Transpose()*delta;
   auto aim=tttd::solve(local.x,local.y,local.z);
   if(profile.trajectory==tttd::Trajectory::HighArc){auto arc=tttd::limitedLob(std::hypot(local.x,local.y),local.z,g);if(arc){aim.pitch=-arc->elevation;aim.withinElevation=true;}else aim.withinElevation=false;}
   float wantedYaw=aim.yaw,wantedPitch=aim.pitch;
   s.yaw=approach(s.yaw,wantedYaw,pi*dt,true);s.pitch=approach(s.pitch,wantedPitch,(profile.trajectory==tttd::Trajectory::HighArc?pi/18:pi)*dt);
   yaw->local.rotate.EulerAnglesToAxesZXY(0,0,s.yaw);pitch->local.rotate.EulerAnglesToAxesZXY(s.pitch,0,0);
   world(yaw);
   bool aligned=std::abs(std::remainder(wantedYaw-s.yaw,2*pi))<.035f&&std::abs(wantedPitch-s.pitch)<.035f&&aim.withinElevation;
   // Resource diagnostics must not silently disable an otherwise valid engine shot.
   // Approved direct presentation no longer depends on the failed magic model cache.
   auto* muzzle=root->GetObjectByName("HTMuzzle1");auto firePoint=muzzle?muzzle->world.translate:pitch->world.translate;
   if(s.kind==tttd::TurretKind::Rapid&&muzzle&&spin->parent){auto point=spin->world.rotate.Transpose()*(muzzle->world.translate-spin->world.translate);point={0,point.y,std::hypot(point.x,point.z)};firePoint=spin->world.translate+spin->parent->world.rotate*point;}
   const auto flameDirection=muzzle?tttd::flameBore(muzzle->world.rotate,profile.range,RE::NiPoint3{}):std::optional<RE::NiPoint3>{};
   if(s.kind==tttd::TurretKind::Heavy&&!flameDirection)aligned=false;
   if(s.kind==tttd::TurretKind::Heavy&&aligned)s.flamePhase=std::fmod(s.flamePhase+dt,3.5f);
   if(s.kind==tttd::TurretKind::LongRange||s.kind==tttd::TurretKind::Howitzer){
    RE::NiPoint3 chargeAxis{muzzle?muzzle->world.rotate.entry[0][1]:0.f,muzzle?muzzle->world.rotate.entry[1][1]:1.f,muzzle?muzzle->world.rotate.entry[2][1]:0.f};
    if(!aligned){s.charged=false;approvedVfx::charge(s,static_cast<unsigned>(idx),firePoint,chargeAxis,false,dt);}
    else{if(!s.charged&&s.cooldown<=.6f){s.charged=true;if(s.cooldown<=0)s.cooldown=.6f;}approvedVfx::charge(s,static_cast<unsigned>(idx),firePoint,chargeAxis,true,dt);}
   }
   if(aligned&&muzzle&&bullet&&(profile.trajectory==tttd::Trajectory::HighArc||clear(t.get(),firePoint,predicted))) {
    firing=s.kind!=tttd::TurretKind::Heavy||tttd::growth::flameActive(s.flamePhase);
    if(s.kind==tttd::TurretKind::Heavy)approvedVfx::flame(s,static_cast<unsigned>(idx),firePoint,*flameDirection,profile.range,firing,dt);
    if(firing&&s.cooldown<=0&&s.speed>=profile.spinToFire&&profile.ready&&(s.kind!=tttd::TurretKind::LongRange||s.chargeTime<=0)) {
     [&]{
     auto skills=trackedSkills(p);
     if(!skills){
      if(!s.fireProbeLogged)SKSE::log::error("FIRE_REJECT invalid ActorValueOwner or skill values turret={:08X}",t->GetFormID());
      s.fireProbeLogged=true;s.cooldown=.5f;return;
     }
     auto origin=firePoint;auto d=s.kind==tttd::TurretKind::Heavy?*flameDirection:predictedTarget(s,a.get(),profile,origin,g)-origin;
     RE::Projectile::ProjectileRot rotation{-std::atan2(d.z,std::hypot(d.x,d.y)),std::atan2(d.x,d.y)};
     std::optional<RE::NiPoint3> lobVelocity;float plannedFlight=length(d)/std::max(1.f,profile.projectileSpeed),travelBudget=profile.range;
     if(profile.trajectory==tttd::Trajectory::HighArc){
      auto arc=tttd::limitedLob(std::hypot(d.x,d.y),d.z,g);
      if(!arc){s.cooldown=.5f;return;}
      rotation.x=-arc->elevation;
      RE::NiPoint3 velocity{std::sin(rotation.z)*std::cos(rotation.x)*arc->speed,std::cos(rotation.z)*std::cos(rotation.x)*arc->speed,-std::sin(rotation.x)*arc->speed};
      lobVelocity=velocity;plannedFlight=arc->time;travelBudget=tttd::lobTravelBudget(profile.range,*arc,g);
      if(!arcClear(t.get(),origin,velocity,g,arc->time)){s.cooldown=.5f;return;}
     }
     auto proxy=s.proxy.get();if(!proxy||!s.proxyFiltered){s.cooldown=.1f;return;}
     // FlameProjectile updates from its shooter; never bind that visual stream to the player.
     RE::Projectile::LaunchData launch(s.kind==tttd::TurretKind::Heavy?proxy.get():p,origin,rotation,bullet);
     if(s.kind==tttd::TurretKind::Rapid){if(!rapidAmmo||!rapidWeapon||!rapidProjectile){s.cooldown=.5f;return;}RE::Projectile::LaunchData physical(p,origin,rotation,rapidAmmo,rapidWeapon);launch=physical;launch.projectileBase=rapidProjectile;}

     if(!shotProjectiles[static_cast<unsigned>(s.kind)]){s.cooldown=.5f;return;}launch.projectileBase=shotProjectiles[static_cast<unsigned>(s.kind)];
 if(s.kind!=tttd::TurretKind::Rapid)launch.castingSource=RE::MagicSystem::CastingSource::kInstant;
     launch.parentCell=t->GetParentCell();launch.desiredTarget=lobVelocity?nullptr:a.get();launch.autoAim=false;launch.alwaysHit=false;launch.deferInitialization=false;launch.useOrigin=true;
     launch.power=(panelSettings.damagePercent/100.f)*skills->multiplier*(profile.baseDamage/bulletMagnitudes[static_cast<std::size_t>(s.kind)])*s.buff.multiplier();
     if(s.kind==tttd::TurretKind::Heavy||s.kind==tttd::TurretKind::Rapid)launch.power=1;
     if(!s.fireProbeLogged) {
      SKSE::log::info("FIRE_BEGIN turret={:08X} target={:08X} smithing={} enchanting={} power={} muzzle=({},{},{})",t->GetFormID(),a->GetFormID(),skills->smithing,skills->enchanting,launch.power,origin.x,origin.y,origin.z);
      s.fireProbeLogged=true;
     }
     if(s.kind==tttd::TurretKind::Heavy)proxy->SetAngle({rotation.x,0,rotation.z});
     
     RE::ProjectileHandle result;const bool coneShot=s.kind==tttd::TurretKind::Heavy;if(!coneShot)RE::Projectile::Launch(&result,launch);
     if(result&&(s.kind==tttd::TurretKind::LongRange||s.kind==tttd::TurretKind::Howitzer)){s.charged=false;s.chargeTime=0;}
     if(result){result.get()->GetProjectileRuntimeData().range=travelBudget;tttd::trace::begin(result,a.get(),static_cast<unsigned>(s.kind),origin,plannedFlight,travelBudget);approvedVfx::shot(t.get(),result,s.kind,origin,origin+d);}
     if(result&&s.kind==tttd::TurretKind::Rapid){auto projectile=result.get();auto& runtime=projectile->GetProjectileRuntimeData();runtime.range=profile.range;runtime.distanceMoved=0;const float norm=length(d);if(norm>.01f&&!tttd::setLaunchVelocity(projectile.get(),d*(profile.projectileSpeed/norm),30000.f))SKSE::log::warn("RAPID_SPEED_SETUP failed speed={}",projectile->GetSpeed());runtime.weaponDamage=profile.baseDamage*skills->multiplier*s.buff.multiplier()*(panelSettings.damagePercent/100.f);}
     if(result){auto norm=length(d);auto velocity=lobVelocity.value_or(norm>.01f?d*(profile.projectileSpeed/norm):RE::NiPoint3{});transport::watch(result,s.kind,origin,velocity,travelBudget,g,profile.baseDamage*skills->multiplier*s.buff.multiplier()*(panelSettings.damagePercent/100.f));}
     // Apply the mortar speed only after model initialization in transport::tick.
     // Scaling speedMult here made initialization scale the travel range as well.
     if(result||coneShot) {
      // Physical shots are followed through their actual lifetime, not one fixed HP sample.
      if(result){result.get()->GetProjectileRuntimeData().transparency=1.f;if(s.shot==0)projectileProbes.push_back({result,0,s.kind});
      if(s.shot==0){auto projectile=result.get();SKSE::log::info("PROJECTILE_PROBE kind={} ref={:08X} base={:08X} speed={} range={} transparency={} loaded3D={}",static_cast<unsigned>(s.kind),projectile->GetFormID(),projectile->GetProjectileBase()?projectile->GetProjectileBase()->GetFormID():0,projectile->GetSpeed(),projectile->GetProjectileRuntimeData().range,projectile->GetProjectileRuntimeData().transparency,projectile->Get3D()!=nullptr);}
      }
      if(s.kind==tttd::TurretKind::Heavy)flamePulse(s,progress,p,origin,d,skills->multiplier*s.buff.multiplier()*(panelSettings.damagePercent/100.f));
      victims[a->GetFormID()]={now,xp()};s.recoil=profile.recoil;s.flashBarrel=0;s.flash=.065f;s.shot++;
      auto* shotSound=shotSounds[static_cast<unsigned>(s.kind)];
      if(s.kind==tttd::TurretKind::Heavy&&!s.flameAudio&&shotSound&&shotSound->soundDescriptor){if(auto* audio=RE::BSAudioManager::GetSingleton())if(audio->GetSoundHandle(s.flameSound,shotSound->soundDescriptor)&&positionSound(s.flameSound,origin)){s.flameSound.Play();s.flameAudio=true;}}
      if(s.kind!=tttd::TurretKind::Heavy&&shotSound&&shotSound->soundDescriptor)if(auto* audio=RE::BSAudioManager::GetSingleton()) {RE::BSSoundHandle h;if(audio->GetSoundHandle(h,shotSound->soundDescriptor)&&positionSound(h,origin))h.Play();}
      if(s.shot==1)SKSE::log::info("FIRST_SHOT turret={:08X} target={:08X} power={} playerXP={}",t->GetFormID(),a->GetFormID(),launch.power,xp());
     }
     s.cooldown=1.f/profile.shotsPerSecond;
     }();
    }
   }
  }
  if(s.kind==tttd::TurretKind::Heavy&&!firing)approvedVfx::flame(s,static_cast<unsigned>(idx),{}, {},0,false,dt);
  if(!firing&&s.flameAudio){s.flameSound.Stop();s.flameAudio=false;}
  s.speed=approach(s.speed,firing?profile.spinSpeed:0.f,75.f*dt);
  s.recoil=std::max(0.f,s.recoil-dt*20);recoil->local.translate={0,-s.recoil,0};
  world(yaw);
  for(unsigned j=0;j<3;j++)if(auto* f=root->GetObjectByName(std::array<const char*,3>{"HTFlash1","HTFlash2","HTFlash3"}[j])){f->local.scale=(s.kind==tttd::TurretKind::Rapid&&s.flash>0&&j==0)?1.f:.001f;if(s.kind==tttd::TurretKind::Rapid&&j==0&&f->parent&&spin->parent){auto* muzzle=root->GetObjectByName("HTMuzzle1");if(muzzle){auto local=spin->world.rotate.Transpose()*(muzzle->world.translate-spin->world.translate);local={0,local.y,std::hypot(local.x,local.z)};auto fixed=spin->world.translate+spin->parent->world.rotate*local;f->local.translate=f->parent->world.rotate.Transpose()*(fixed-f->parent->world.translate);f->local.rotate=f->parent->world.rotate.Transpose()*spin->parent->world.rotate;}}}
  world(yaw);
  if(cam) {
   auto anchor=t->GetPosition();anchor.z+=172.f;float x,y,z;
   if(length(anchor-p->GetPosition())<3500&&cam->WorldPtToScreenPt3(anchor,x,y,z,1e-5f)&&z>0&&x>0&&x<1&&y>0&&y<1&&clear(t.get(),cam->world.translate,anchor)) {
    if(markers.size()>1)markers+=",";
    markers+=std::format("{{\"id\":{},\"x\":{},\"y\":{},\"fraction\":{},\"seconds\":{},\"buff\":{},\"health\":{},\"maxHealth\":{}}}",idx,x,1-y,s.left/s.total,s.left,s.buff.left,health(s),s.maxHealth);
   }
  }
 }
 if(auto ranges=rangeOverlay(cam,progress);!ranges.empty()){if(markers.size()>1)markers+=",";markers+=ranges;}
 if(auto preview=placementPreview(p,cam);!preview.empty()){if(markers.size()>1)markers+=",";markers+=preview;}markers+="]";publish();tttd::collision::publish({slots[0].proxy,slots[1].proxy,slots[2].proxy},p);sendUI(markers);
 static float collisionLog=0;collisionLog+=elapsed;if(collisionLog>=3){collisionLog=0;if(std::any_of(slots.begin(),slots.end(),[](const Slot& s){return s.proxyFiltered;}))SKSE::log::info("COLLISION_PAIRS hostileAllowed={} friendlyDenied={} friendlyProjectilesSkipped={}",tttd::collision::allowed.load(),tttd::collision::denied.load(),friendlyImpactsSkipped.load());}
 powerCooldown=std::max(0.f,powerCooldown.load()-elapsed);
 std::erase_if(victims,[&](auto& v){return std::chrono::duration<float>(now-v.second.shot).count()>10;});
}
std::int32_t version(RE::StaticFunctionTag*){return 4;}
void attach(RE::StaticFunctionTag*,RE::TESObjectREFR* t,float lifetime) {
 if(!t||!std::isfinite(lifetime)||lifetime<=0)return;
 auto handle=t->CreateRefHandle();auto e=epoch.load();
 SKSE::GetTaskInterface()->AddTask([handle,lifetime,e]{
  if(e!=epoch)return;auto t=handle.get();if(!t||!t->Get3D())return;
  for(auto& slot:slots)if(slot.turret==handle)return;
  const auto count=std::count_if(slots.begin(),slots.end(),[](auto& s){return s.turret.get()&&s.left>0;});
  if(count>=tttd::growth::capacity(currentGrowth())){SKSE::log::info("ATTACH_REJECT capacity");return;}
  auto it=std::find_if(slots.begin(),slots.end(),[](auto& s){return !s.turret.get()||s.left<=0;});
  if(it==slots.end()){SKSE::log::error("Attach rejected: all three slots occupied");return;}
  *it={};it->turret=handle;it->left=it->total=lifetime;it->serial=++serial;publish();
  SKSE::log::info("ATTACH {:08X} lifetime={}",t->GetFormID(),lifetime);
 });
}
float remaining(RE::StaticFunctionTag*,RE::TESObjectREFR* t) {
 if(!t)return 0;std::lock_guard lock(publishedLock);for(auto& p:published)if(p.id==t->GetFormID())return p.remaining;return -1.f;
}
void detach(RE::StaticFunctionTag*,RE::TESObjectREFR* t) {
 if(!t)return;auto handle=t->CreateRefHandle();auto e=epoch.load();
 SKSE::GetTaskInterface()->AddTask([handle,e]{if(e!=epoch)return;for(auto& s:slots)if(s.turret==handle)retire(s);publish();});
}
#include "progression_panel.inl"
#include "selection_wheel.inl"
bool bind(RE::BSScript::IVirtualMachine* vm) {
 vm->RegisterFunction("AcceptCombatProxy","TTTDNative",acceptCombatProxy,false);
 vm->RegisterFunction("GetVersion","TTTDNative",version,false);
 vm->RegisterFunction("Attach","TTTDNative",attach,false);
 vm->RegisterFunction("Remaining","TTTDNative",remaining,false);
 vm->RegisterFunction("Detach","TTTDNative",detach,false);
 vm->RegisterFunction("OpenPanel","TTTDNative",openPanelNative,false);
 vm->RegisterFunction("BuffAll","TTTDNative",buffAllNative,false);
 vm->RegisterFunction("SyncProgress","TTTDNative",syncProgressNative,false);return true;
}
struct DeathSink:RE::BSTEventSink<RE::TESDeathEvent> {
 RE::BSEventNotifyControl ProcessEvent(const RE::TESDeathEvent* e,RE::BSTEventSource<RE::TESDeathEvent>*) override {
  if(e&&e->dead&&e->actorDying) {
   auto id=e->actorDying->GetFormID();auto killer=e->actorKiller?e->actorKiller->GetFormID():0;auto generation=epoch.load();
   SKSE::GetTaskInterface()->AddTask([id,killer,generation]{if(generation!=epoch)return;auto it=victims.find(id);if(it==victims.end())return;SKSE::log::info("DEATH_AUDIT victim={:08X} killer={:08X} playerCredit={} xpBeforeLastShot={} xpAfterDeath={}",id,killer,killer==0x14,it->second.xp,xp());victims.erase(it);});
  }return RE::BSEventNotifyControl::kContinue;
 }
} deathSink;
void message(SKSE::MessagingInterface::Message* m) {
 if(m->type==SKSE::MessagingInterface::kPostLoad)prisma=static_cast<PRISMA_UI_API::IVPrismaUI1*>(PRISMA_UI_API::RequestPluginAPI(PRISMA_UI_API::InterfaceVersion::V1));
 if(m->type==SKSE::MessagingInterface::kDataLoaded) {
  if(auto* forms=RE::TESDataHandler::GetSingleton()){for(unsigned i=0;i<3;++i)approvedVfx::auraArts[i]=forms->LookupForm<RE::BGSArtObject>(0x82F+i,plugin);SKSE::log::info("AURA_ART_FORMS ready={}",std::all_of(approvedVfx::auraArts.begin(),approvedVfx::auraArts.end(),[](auto* form){return form!=nullptr;}));}
  auto* data=RE::TESDataHandler::GetSingleton();approvedVfx::resolve(data);installationHologram::resolve(data);sound=data->LookupForm<RE::BGSSoundDescriptorForm>(0x804,plugin);
  approvedVfx::buffShader=data->LookupForm<RE::TESEffectShader>(0x82E,plugin);approvedVfx::warmLight=data->LookupForm<RE::TESObjectLIGH>(0x82C,plugin);approvedVfx::coldLight=data->LookupForm<RE::TESObjectLIGH>(0x82D,plugin);frostChargeArt=data->LookupForm<RE::BGSArtObject>(0x82B,plugin);shotProjectiles={data->LookupForm<RE::BGSProjectile>(0x805,plugin),data->LookupForm<RE::BGSProjectile>(0x80B,plugin),data->LookupForm<RE::BGSProjectile>(0x80C,plugin),data->LookupForm<RE::BGSProjectile>(0x80D,plugin)};proxyBase=data->LookupForm<RE::TESNPC>(0x827,plugin);flameDamage=data->LookupForm<RE::SpellItem>(0x82A,plugin);rapidProjectile=data->LookupForm<RE::BGSProjectile>(0x805,plugin);rapidAmmo=data->LookupForm<RE::TESAmmo>(0x1397D,"Skyrim.esm");rapidWeapon=data->LookupForm<RE::TESObjectWEAP>(0x13985,"Skyrim.esm");
  shotSounds={data->LookupForm<RE::BGSSoundDescriptorForm>(0x10D9FC,"Skyrim.esm"),data->LookupForm<RE::BGSSoundDescriptorForm>(0x3E5E4,"Skyrim.esm"),data->LookupForm<RE::BGSSoundDescriptorForm>(0x3EAC6,"Skyrim.esm"),data->LookupForm<RE::BGSSoundDescriptorForm>(0x3F2EA,"Skyrim.esm")};
  std::array<RE::BGSProjectile*,4> placementForms{};constexpr std::array<std::uint32_t,4> baseIDs{0x800,0x808,0x809,0x80A};
  for(std::size_t i=0;i<4;i++){
   auto* shot=data->LookupForm<RE::SpellItem>(tttd::profiles[i].spellLocalID,plugin);
   if(shot){auto* effect=i==1?data->LookupForm<RE::EffectSetting>(0x80E,plugin):i==2?data->LookupForm<RE::EffectSetting>(0x80F,plugin):shot->GetAVEffect();RE::Effect* payload=nullptr;for(auto* candidate:shot->effects)if(candidate&&candidate->baseEffect==effect){payload=candidate;break;}if(effect&&effect->data.projectileBase&&payload&&std::isfinite(payload->effectItem.magnitude)&&(payload->effectItem.magnitude>0||i==1)){bullets[i]=shot;bulletMagnitudes[i]=std::max(1.f,payload->effectItem.magnitude);}}
   turretBases[i]=data->LookupForm<RE::TESObjectACTI>(baseIDs[i],plugin);placementForms[i]=data->LookupForm<RE::BGSProjectile>(static_cast<std::uint32_t>(0x814+i),plugin);
   SKSE::log::info("DATA_PROFILE kind={} shot={} base={} deployProjectile={}",i,bool(bullets[i]),bool(turretBases[i]),bool(placementForms[i]));
  }
  tttd::placement::ignoreFriendlyImpact=ignoreFriendlyProjectile;tttd::placement::filterContactsFor=filterOwnProjectileContacts;tttd::placement::installArrowSafety();installWrenchDamageGuard();installWrenchHitScope();tttd::collision::install();tttd::placement::install(placementForms,[](tttd::TurretKind kind,const RE::NiPoint3& point,RE::FormID cell){auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([kind,point,cell,e]{if(ready&&e==epoch)deploy(kind,point,cell);});});tttd::placement::installContactSafety();
  SKSE::log::info("DATA_LOADED sound={} prisma={}",bool(sound),bool(prisma));
  if(auto* events=RE::ScriptEventSourceHolder::GetSingleton()){events->AddEventSink(&deathSink);events->AddEventSink(&wrenchHitSink);}
  if(auto* actions=SKSE::GetActionEventSource())actions->AddEventSink(&wrenchActionSink);
  if(prisma)SKSE::GetTaskInterface()->AddUITask([]{view=prisma->CreateView("TTTD/index.html",[](PrismaView){dom=true;});});
  ready=true;
 }
 if(m->type==SKSE::MessagingInterface::kPreLoadGame)reset(false);
 if(m->type==SKSE::MessagingInterface::kPostLoadGame||m->type==SKSE::MessagingInterface::kNewGame)reset(true);
}
bool supported(REL::Version v){return tttd::supportsRuntime(v);}
}
extern "C" __declspec(dllexport) constinit SKSE::PluginDeclaration SKSEPlugin_Version({.Version={0,6,23,0},.Name="TTTDNative",.StructCompatibility=SKSE::StructCompatibility::Independent,.RuntimeCompatibility=SKSE::VersionIndependence::AddressLibrary});
extern "C" __declspec(dllexport) bool SKSEPlugin_Query(const SKSE::QueryInterface* s,SKSE::PluginInfo* i) {
 i->infoVersion=SKSE::PluginInfo::kVersion;i->name="TTTDNative";i->version=REL::Version{0,6,23,0}.pack();return !s->IsEditor()&&supported(s->RuntimeVersion());
}
extern "C" __declspec(dllexport) bool SKSEPlugin_Load(const SKSE::LoadInterface* s) {
 if(s->IsEditor()||!supported(s->RuntimeVersion()))return false;
 auto path=SKSE::log::log_directory();if(!path)return false;*path/="TTTDNative.log";
 auto logger=std::make_shared<spdlog::logger>("TTTD",std::make_shared<spdlog::sinks::basic_file_sink_mt>(path->string(),true));spdlog::set_default_logger(logger);spdlog::flush_on(spdlog::level::info);
 panelSettingsPath=settingsOwnerPath();
 if(panelSettingsPath.empty())SKSE::log::error("PANEL_SETTINGS owner resolution failed; file writes disabled");
 else{std::error_code ec;const bool present=std::filesystem::exists(panelSettingsPath,ec);
  if(present)loadPanelSettings();
  else if(!ec){auto owner=panelSettingsPath;panelSettingsPath=path->parent_path()/"TTTDSettings.ini";loadPanelSettings();panelSettingsPath=owner;if(!savePanelSettings())SKSE::log::error("PANEL_SETTINGS initial write failed");}
  const auto utf8=panelSettingsPath.u8string();SKSE::log::info("PANEL_SETTINGS file={}",std::string_view(reinterpret_cast<const char*>(utf8.data()),utf8.size()));
 }
 SKSE::Init(s,false);SKSE::log::info("TTTDNative 0.6.23-cp057 runtime={}",s->RuntimeVersion().string());
 if(!SKSE::GetTaskInterface()||!SKSE::GetMessagingInterface()||!SKSE::GetPapyrusInterface())return false;
 SKSE::GetMessagingInterface()->RegisterListener(message);SKSE::GetPapyrusInterface()->Register(bind);
 if(auto* serialization=SKSE::GetSerializationInterface()){
  serialization->SetUniqueID(0x44545454);serialization->SetSaveCallback(saveGrowth);serialization->SetLoadCallback(loadGrowth);serialization->SetRevertCallback(revertGrowth);
 }else return false;
 // Worker reads only Win32 keyboard/foreground state and atomics, then schedules UI/main tasks. No game objects are accessed on this thread.
 std::thread([]{for(;;){std::this_thread::sleep_for(std::chrono::milliseconds(33));pollPanelEscape();if(ready&&!pending.exchange(true)){auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{if(ready&&e==epoch)tick();pending=false;});}}}).detach();
 return true;
}










