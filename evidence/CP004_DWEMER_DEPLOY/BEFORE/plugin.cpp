#include <RE/Skyrim.h>
#include <SKSE/SKSE.h>
#include <spdlog/sinks/basic_file_sink.h>
#include <atomic>
#include <chrono>
#include <mutex>
#include <thread>
#include <numbers>
#include "PrismaUI_API.h"
#include "turret_math.hpp"
#include "engine_adapters.hpp"
#include "turret_profiles.hpp"

namespace {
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
 RE::ObjectRefHandle turret; RE::ActorHandle target;
 float left{},total{},yaw{},pitch{},spin{},speed{},recoil{},scan{},cooldown{};
 unsigned shot{},flashBarrel{};float flash{};bool fireProbeLogged{};std::uint64_t serial{};
};
std::array<Slot,3> slots{};
std::uint64_t serial=0;
RE::SpellItem* bullet{};
float bulletMagnitude=9.f;
RE::BGSSoundDescriptorForm* sound{};
PRISMA_UI_API::IVPrismaUI1* prisma{};
PrismaView view{};
std::string uiMessage="[]";
Clock::time_point last=Clock::now();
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
 auto p=a->GetPosition(); p.z+=a->TESObjectREFR::GetHeight()*.6f; return p;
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
 if(!a||!t)return false;
 auto* ac=a->GetParentCell();auto* tc=t->GetParentCell();
 if(!ac||!tc||(ac!=tc&&(ac->IsInteriorCell()||tc->IsInteriorCell())))return false;
 return a&&a!=p&&!a->IsDead()&&!a->IsDisabled()&&a->Get3D()&&!a->IsChild()&&!a->IsGhost()&&!a->IsPlayerTeammate()&&a->IsHostileToActor(p)&&a->GetWorldspace()==t->GetWorldspace()&&length(a->GetPosition()-t->GetPosition())<=profile.range;
}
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
void publish() {
 std::lock_guard lock(publishedLock);
 for(size_t i=0;i<3;i++) { auto t=slots[i].turret.get(); published[i]={t?t->GetFormID():0,slots[i].left}; }
}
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
 ready=false;const auto next=++epoch;
 {std::lock_guard lock(publishedLock);published={};}
 sendUI("[]");
 SKSE::GetTaskInterface()->AddTask([next,resume]{
  if(next!=epoch)return;slots={};victims.clear();serial=0;publish();last=Clock::now();ready=resume;
 });
}
void tick() {
 auto now=Clock::now();float elapsed=std::chrono::duration<float>(now-last).count();float dt=std::min(elapsed,.1f);last=now;
 auto* ui=RE::UI::GetSingleton(); auto* p=RE::PlayerCharacter::GetSingleton();
 if(!p||!ui||ui->GameIsPaused()){sendUI("[]");return;}
 if(p->IsDead()||!p->Get3D()){slots={};publish();sendUI("[]");return;}
 auto* pc=RE::PlayerCamera::GetSingleton();auto* cam=pc?camera(pc->cameraRoot.get()):nullptr;
 std::string markers="[";
 for(size_t idx=0;idx<slots.size();idx++) {
  auto& s=slots[idx];auto t=s.turret.get();const auto& profile=tttd::profile(s.kind);
  if(!t)continue;
  if(t->IsDisabled()||!t->Get3D()||t->GetParentCell()!=p->GetParentCell()){s.left=0;continue;}
  s.left=std::max(0.f,s.left-elapsed);if(s.left<=0)continue;
  auto* root=t->Get3D();auto* yaw=root->GetObjectByName("HTYaw");auto* pitch=root->GetObjectByName("HTPitch");auto* spin=root->GetObjectByName("HTBarrelSpin");auto* recoil=root->GetObjectByName("HTRecoil");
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
    if(valid(candidate,t.get(),profile)) {auto delta=aimpoint(candidate)-origin;float elevation=std::atan2(delta.z,std::hypot(delta.x,delta.y));float d=length(candidate->GetPosition()-t->GetPosition());if(elevation>=-pi/12&&elevation<=pi*85/180&&d<distance&&clear(t.get(),origin,aimpoint(candidate))){best=candidate;distance=d;}}
    return RE::BSContainer::ForEachResult::kContinue;
   });
   auto next=best?best->GetHandle():RE::ActorHandle{};
   if(next!=s.target)SKSE::log::info("TARGET turret={:08X} actor={:08X}",t->GetFormID(),best?best->GetFormID():0);
   s.target=next;a=s.target.get();
  }
  bool firing=false;
  if(a&&valid(a.get(),t.get(),profile)) {
   auto delta=aimpoint(a.get())-pitch->world.translate;
   auto local=yaw->parent->world.rotate.Transpose()*delta;
   auto aim=tttd::solve(local.x,local.y,local.z);
   float wantedYaw=aim.yaw,wantedPitch=aim.pitch;
   s.yaw=approach(s.yaw,wantedYaw,pi*dt,true);s.pitch=approach(s.pitch,wantedPitch,pi*dt);
   yaw->local.rotate.EulerAnglesToAxesZXY(0,0,s.yaw);pitch->local.rotate.EulerAnglesToAxesZXY(s.pitch,0,0);
   world(yaw);
   bool aligned=std::abs(std::remainder(wantedYaw-s.yaw,2*pi))<.035f&&std::abs(wantedPitch-s.pitch)<.035f&&aim.withinElevation;
   auto* muzzle=root->GetObjectByName(std::array<const char*,3>{"HTMuzzle1","HTMuzzle2","HTMuzzle3"}[s.shot%3]);
   if(aligned&&muzzle&&bullet&&clear(t.get(),muzzle->world.translate,aimpoint(a.get()))) {
    firing=true;
    if(s.cooldown<=0&&s.speed>=profile.spinToFire&&profile.ready) {
     auto skills=tttd::readSkillDamage(p);
     if(!skills){
      if(!s.fireProbeLogged)SKSE::log::error("FIRE_REJECT invalid ActorValueOwner or skill values turret={:08X}",t->GetFormID());
      s.fireProbeLogged=true;s.cooldown=.5f;continue;
     }
     auto origin=muzzle->world.translate;auto d=aimpoint(a.get())-origin;
     RE::Projectile::ProjectileRot rotation{-std::atan2(d.z,std::hypot(d.x,d.y)),std::atan2(d.x,d.y)};
     RE::Projectile::LaunchData launch(p,origin,rotation,bullet);
     launch.parentCell=t->GetParentCell();launch.desiredTarget=a.get();launch.autoAim=false;
     launch.power=skills->multiplier*(profile.baseDamage/bulletMagnitude);
     if(!s.fireProbeLogged) {
      SKSE::log::info("FIRE_BEGIN turret={:08X} target={:08X} smithing={} enchanting={} power={} muzzle=({},{},{})",t->GetFormID(),a->GetFormID(),skills->smithing,skills->enchanting,launch.power,origin.x,origin.y,origin.z);
      s.fireProbeLogged=true;
     }
     RE::ProjectileHandle result; RE::Projectile::Launch(&result,launch);
     if(result) {
      victims[a->GetFormID()]={now,xp()};s.recoil=profile.recoil;s.flashBarrel=s.shot%3;s.flash=.065f;s.shot++;
      if(sound&&sound->soundDescriptor)if(auto* audio=RE::BSAudioManager::GetSingleton()) {RE::BSSoundHandle h;if(audio->GetSoundHandle(h,sound->soundDescriptor)&&positionSound(h,origin))h.Play();}
      if(s.shot==1)SKSE::log::info("FIRST_SHOT turret={:08X} target={:08X} power={} playerXP={}",t->GetFormID(),a->GetFormID(),launch.power,xp());
     }
     s.cooldown=1.f/profile.shotsPerSecond;
    }
   }
  }
  s.speed=approach(s.speed,firing?profile.spinSpeed:0.f,75.f*dt);
  s.recoil=std::max(0.f,s.recoil-dt*20);recoil->local.translate={0,-s.recoil,0};
  for(unsigned j=0;j<3;j++)if(auto* f=root->GetObjectByName(std::array<const char*,3>{"HTFlash1","HTFlash2","HTFlash3"}[j]))f->local.scale=(s.flash>0&&j==s.flashBarrel)?1.f:.001f;
  world(yaw);
  if(cam) {
   auto anchor=t->GetPosition();anchor.z+=172.f;float x,y,z;
   if(length(anchor-p->GetPosition())<3500&&cam->WorldPtToScreenPt3(anchor,x,y,z,1e-5f)&&z>0&&x>0&&x<1&&y>0&&y<1&&clear(t.get(),cam->world.translate,anchor)) {
    if(markers.size()>1)markers+=",";
    markers+=std::format("{{\"id\":{},\"x\":{},\"y\":{},\"fraction\":{},\"seconds\":{}}}",idx,x,1-y,s.left/s.total,s.left);
   }
  }
 }
 markers+="]";publish();sendUI(markers);
 std::erase_if(victims,[&](auto& v){return std::chrono::duration<float>(now-v.second.shot).count()>10;});
}
std::int32_t version(RE::StaticFunctionTag*){return 2;}
void attach(RE::StaticFunctionTag*,RE::TESObjectREFR* t,float lifetime) {
 if(!t||!std::isfinite(lifetime)||lifetime<=0)return;
 auto handle=t->CreateRefHandle();auto e=epoch.load();
 SKSE::GetTaskInterface()->AddTask([handle,lifetime,e]{
  if(e!=epoch)return;auto t=handle.get();if(!t||!t->Get3D())return;
  for(auto& slot:slots)if(slot.turret==handle)return;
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
 SKSE::GetTaskInterface()->AddTask([handle,e]{if(e!=epoch)return;for(auto& s:slots)if(s.turret==handle)s={};publish();});
}
bool bind(RE::BSScript::IVirtualMachine* vm) {
 vm->RegisterFunction("GetVersion","TTTDNative",version,false);
 vm->RegisterFunction("Attach","TTTDNative",attach,false);
 vm->RegisterFunction("Remaining","TTTDNative",remaining,false);
 vm->RegisterFunction("Detach","TTTDNative",detach,false);return true;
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
  auto* data=RE::TESDataHandler::GetSingleton();bullet=data->LookupForm<RE::SpellItem>(tttd::profile(tttd::TurretKind::Rapid).spellLocalID,plugin);sound=data->LookupForm<RE::BGSSoundDescriptorForm>(0x804,plugin);
  if(bullet){auto* effect=bullet->GetAVEffect();auto* payload=bullet->GetCostliestEffectItem();if(!effect||!effect->data.projectileBase||!payload||!std::isfinite(payload->effectItem.magnitude)||payload->effectItem.magnitude<=0){SKSE::log::error("DATA_CONTRACT_FAIL bullet has no launchable AV effect/projectile/magnitude");bullet=nullptr;}else bulletMagnitude=payload->effectItem.magnitude;}
  SKSE::log::info("DATA_LOADED bullet={} sound={} prisma={}",bool(bullet),bool(sound),bool(prisma));
  if(auto* events=RE::ScriptEventSourceHolder::GetSingleton())events->AddEventSink(&deathSink);
  if(prisma)SKSE::GetTaskInterface()->AddUITask([]{view=prisma->CreateView("TTTD/index.html",[](PrismaView){dom=true;});});
  ready=true;
 }
 if(m->type==SKSE::MessagingInterface::kPreLoadGame)reset(false);
 if(m->type==SKSE::MessagingInterface::kPostLoadGame||m->type==SKSE::MessagingInterface::kNewGame)reset(true);
}
bool supported(REL::Version v){return v==REL::Version{1,5,97,0}||v==REL::Version{1,6,1170,0};}
}
extern "C" __declspec(dllexport) constinit SKSE::PluginDeclaration SKSEPlugin_Version({.Version={0,2,0,2},.Name="TTTDNative",.StructCompatibility=SKSE::StructCompatibility::Independent,.RuntimeCompatibility=SKSE::VersionIndependence::AddressLibrary});
extern "C" __declspec(dllexport) bool SKSEPlugin_Query(const SKSE::QueryInterface* s,SKSE::PluginInfo* i) {
 i->infoVersion=SKSE::PluginInfo::kVersion;i->name="TTTDNative";i->version=REL::Version{0,2,0,2}.pack();return !s->IsEditor()&&s->RuntimeVersion()==REL::Version{1,5,97,0};
}
extern "C" __declspec(dllexport) bool SKSEPlugin_Load(const SKSE::LoadInterface* s) {
 if(s->IsEditor()||!supported(s->RuntimeVersion()))return false;
 auto path=SKSE::log::log_directory();if(!path)return false;*path/="TTTDNative.log";
 auto logger=std::make_shared<spdlog::logger>("TTTD",std::make_shared<spdlog::sinks::basic_file_sink_mt>(path->string(),true));spdlog::set_default_logger(logger);spdlog::flush_on(spdlog::level::info);
 SKSE::Init(s,false);SKSE::log::info("TTTDNative 0.2.0 HF2 runtime={}",s->RuntimeVersion().string());
 if(!SKSE::GetTaskInterface()||!SKSE::GetMessagingInterface()||!SKSE::GetPapyrusInterface())return false;
 SKSE::GetMessagingInterface()->RegisterListener(message);SKSE::GetPapyrusInterface()->Register(bind);
 // Process-lifetime worker only paces a single pending main-thread task. No engine access here.
 std::thread([]{for(;;){std::this_thread::sleep_for(std::chrono::milliseconds(33));if(ready&&!pending.exchange(true)){auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{if(ready&&e==epoch)tick();pending=false;});}}}).detach();
 return true;
}
