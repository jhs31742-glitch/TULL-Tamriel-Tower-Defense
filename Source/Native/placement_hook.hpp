#pragma once
#include "placement_limits.hpp"
#include <RE/Skyrim.h>
#include <SKSE/SKSE.h>
#include <mutex>
#include <unordered_map>
#include <chrono>
#include <functional>
#include "turret_profiles.hpp"
#include "shot_trace.hpp"
#include "placement_policy.hpp"
namespace tttd::placement {
using Callback=std::function<void(TurretKind,const RE::NiPoint3&,RE::FormID)>;
inline Callback accepted;
using CombatSafety=bool(*)(RE::MissileProjectile*,RE::TESObjectREFR*);
inline CombatSafety ignoreFriendlyImpact{};
inline std::atomic<RE::FormID> shipHull{};
inline std::atomic<float> hullLoss{};
inline void hullHit(RE::Projectile* shot,RE::TESObjectREFR* ref){
 if(!shot||!ref||!shipHull.load()||ref->GetFormID()!=shipHull.load())return;
 auto& r=shot->GetProjectileRuntimeData();
 auto owner=r.shooter.get();if(!owner||owner->GetFormID()==0x14)return;
 auto* actor=owner->As<RE::Actor>();if(!actor||actor->IsPlayerTeammate())return;
 float dmg=0;
 if(r.spell)for(auto* e:r.spell->effects)if(e&&e->baseEffect&&e->baseEffect->IsDetrimental()&&e->baseEffect->data.primaryAV==RE::ActorValue::kHealth)dmg+=std::abs(e->effectItem.magnitude);
 if(r.weaponSource)dmg+=r.weaponSource->GetAttackDamage();
 if(std::isfinite(dmg)&&dmg>0)hullLoss.fetch_add(dmg);
}
using ContactScope=bool(*)(RE::MissileProjectile*);
inline ContactScope filterContactsFor{};
inline std::array<RE::BGSProjectile*,4> forms{};
inline std::mutex lock;
inline std::unordered_map<std::uint64_t,std::chrono::steady_clock::time_point> firstImpacts;
// The SE crash dump proves a pointer return at BD: call [vtable+5E8],
// R13=RAX, then write [R13+48]. The SDK's void declaration loses this ABI.
using Impact=RE::Projectile::ImpactData;
using Function=Impact* (*)(RE::MissileProjectile*,RE::TESObjectREFR*,const RE::NiPoint3&,const RE::NiPoint3&,RE::hkpCollidable*,std::int32_t,bool);
inline Function original{};
using ArrowFunction=Impact*(*)(RE::ArrowProjectile*,RE::TESObjectREFR*,const RE::NiPoint3&,const RE::NiPoint3&,RE::hkpCollidable*,std::int32_t,bool);
inline ArrowFunction originalArrow{};
inline Impact* arrowThunk(RE::ArrowProjectile* arrow,RE::TESObjectREFR* ref,const RE::NiPoint3& point,const RE::NiPoint3& velocity,RE::hkpCollidable* contact,std::int32_t a,bool b){
 hullHit(arrow,ref);
 if(ignoreFriendlyImpact&&ignoreFriendlyImpact(arrow,ref))return nullptr;
 if(arrow&&filterContactsFor&&filterContactsFor(arrow))tttd::trace::enqueue({0,arrow->GetFormID(),ref?ref->GetFormID():0,point,0,arrow->CreateRefHandle().native_handle()});
 return originalArrow?originalArrow(arrow,ref,point,velocity,contact,a,b):nullptr;
}
inline void installArrowSafety(){
 if(originalArrow)return;REL::Relocation<std::uintptr_t> table{RE::VTABLE_ArrowProjectile[0]};
 originalArrow=reinterpret_cast<ArrowFunction*>(table.address())[0xBD];if(!originalArrow)return;
 originalArrow=reinterpret_cast<ArrowFunction>(table.write_vfunc(0xBD,arrowThunk));
 SKSE::log::info("ARROW_SAFETY AddImpact slot=BD ABI=ImpactData*; prior={}",originalArrow!=nullptr);
}
// BE is the pre-damage contact collector entry. Filtering at BD alone is too late:
// its caller can still apply physical damage even when BD returns null.
using ContactsFunction=bool(*)(RE::MissileProjectile*,RE::hkpAllCdPointCollector*);
inline ContactsFunction arrowContacts{},missileContacts{};
template<class Hit,class Reject> inline int compactContacts(Hit* hits,int count,Reject reject){
 int kept=0;for(int i=0;i<count;++i)if(!reject(hits[i])){if(kept!=i)hits[kept]=hits[i];++kept;}return kept;
}
inline bool contactsThunk(RE::MissileProjectile* projectile,RE::hkpAllCdPointCollector* contacts,ContactsFunction prior){
 if(projectile&&contacts&&filterContactsFor&&filterContactsFor(projectile)&&ignoreFriendlyImpact){
  // hkpRootCdPoint is a non-owning POD. Compact without resizing/reallocating Havok's in-place buffer.
  contacts->hits._size=compactContacts(contacts->hits.data(),contacts->hits.size(),[&](const RE::hkpRootCdPoint& hit){
   auto* target=hit.rootCollidableB?RE::TESHavokUtilities::FindCollidableRef(*hit.rootCollidableB):nullptr;
   if(target==projectile)target=hit.rootCollidableA?RE::TESHavokUtilities::FindCollidableRef(*hit.rootCollidableA):nullptr;
   return target&&ignoreFriendlyImpact(projectile,target);
  });
  if(contacts->hits.empty())return true; // pass through removed allies; no engine hit dispatch
 }
 const bool owned=projectile&&filterContactsFor&&filterContactsFor(projectile);tttd::trace::ContactScope scope(owned?projectile->GetFormID():tttd::trace::processingProjectile,owned?projectile->CreateRefHandle().native_handle():tttd::trace::processingHandle);
 return prior?prior(projectile,contacts):true;
}
inline bool arrowContactsThunk(RE::MissileProjectile* p,RE::hkpAllCdPointCollector* c){return contactsThunk(p,c,arrowContacts);}
inline bool missileContactsThunk(RE::MissileProjectile* p,RE::hkpAllCdPointCollector* c){return contactsThunk(p,c,missileContacts);}
inline void installContactSafety(){
 if(arrowContacts||missileContacts)return;
 REL::Relocation<std::uintptr_t> arrow{RE::VTABLE_ArrowProjectile[0]},missile{RE::VTABLE_MissileProjectile[0]};
 arrowContacts=reinterpret_cast<ContactsFunction*>(arrow.address())[0xBE];missileContacts=reinterpret_cast<ContactsFunction*>(missile.address())[0xBE];
 if(!arrowContacts||!missileContacts){arrowContacts=nullptr;missileContacts=nullptr;SKSE::log::error("CONTACT_SAFETY unavailable");return;}
 arrowContacts=reinterpret_cast<ContactsFunction>(arrow.write_vfunc(0xBE,arrowContactsThunk));
 missileContacts=reinterpret_cast<ContactsFunction>(missile.write_vfunc(0xBE,missileContactsThunk));
 SKSE::log::info("CONTACT_SAFETY slot=BE ABI=bool(projectile,collector*); scoped all own shots/deploy; prior chains preserved");
}
inline bool finite(RE::NiPoint3 p){return std::isfinite(p.x)&&std::isfinite(p.y)&&std::isfinite(p.z);}
inline bool ground(RE::MissileProjectile* missile,RE::NiPoint3 point,RE::NiPoint3 incoming,RE::hkpCollidable* contact,const char*& reason){
 reason="invalid_contact_or_vector";if(!contact||!finite(point)||!finite(incoming))return false;
 const auto contactLayer=contact->GetCollisionLayer();using L=RE::COL_LAYER;
 reason="blocked_collision_layer";if(contactLayer==L::kBiped||contactLayer==L::kCharController||contactLayer==L::kDeadBip||contactLayer==L::kBipedNoCC||contactLayer==L::kWater||contactLayer==L::kTrigger||contactLayer==L::kNonCollidable)return false;
 const float magnitude=std::sqrt(incoming.x*incoming.x+incoming.y*incoming.y+incoming.z*incoming.z);
 reason="zero_incoming";if(magnitude<.01f)return false;
 auto* cell=missile->GetParentCell();auto* physics=cell?cell->GetbhkWorld():nullptr;auto* world=physics?physics->GetWorld1():nullptr;
 auto* base=missile->GetProjectileBase();reason="missing_physics_or_base";if(!world||!base)return false;
 const auto layer=base->data.collisionLayer?base->data.collisionLayer->collisionIdx:static_cast<std::uint32_t>(RE::COL_LAYER::kSpell);
 reason="invalid_collision_filter";if(layer>0x7f)return false;
 // POT Siege: the callback argument points opposite to the verified travel axis.
 const auto direction=incoming*(-1.f/magnitude),from=point-direction*16.f,to=point+direction*16.f;
 const float scale=RE::bhkWorld::GetWorldScale();RE::hkpWorldRayCastInput input{};
 input.from=RE::hkVector4(from.x*scale,from.y*scale,from.z*scale,0);input.to=RE::hkVector4(to.x*scale,to.y*scale,to.z*scale,0);
 input.enableShapeCollectionFilter=true;input.filterInfo.filter=(missile->GetCollisionGroup()<<16)|layer;
 RE::hkpWorldRayCastOutput out{};{RE::BSReadLockGuard guard(physics->worldLock);world->CastRay(input,out);}
 reason="ground_probe_miss";if(!out.HasHit()||!std::isfinite(out.hitFraction)||out.hitFraction<0||out.hitFraction>1)return false;
 reason="ground_collider_mismatch";if(out.rootCollidable!=contact)return false;
 alignas(16)float normal[4];_mm_storeu_ps(normal,out.normal.quad);
 const auto hit=from+(to-from)*out.hitFraction,delta=hit-point;
 reason="ground_slope";if(!tttd::placementLimits::slopeAllowed(normal[2]))return false;
 reason="ground_hit_offset";if(delta.x*delta.x+delta.y*delta.y+delta.z*delta.z>64.f)return false;
 reason="OK";return true;
}
inline Impact* thunk(RE::MissileProjectile* missile,RE::TESObjectREFR* ref,const RE::NiPoint3& point,const RE::NiPoint3& velocity,RE::hkpCollidable* contact,std::int32_t a,bool b){
 hullHit(missile,ref);
 if(ignoreFriendlyImpact&&ignoreFriendlyImpact(missile,ref))return nullptr;
 if(missile&&filterContactsFor&&filterContactsFor(missile)){
  tttd::trace::enqueue({0,missile->GetFormID(),ref?ref->GetFormID():0,point,0,missile->CreateRefHandle().native_handle()});
  static std::atomic_uint auditCount{};
  if(auditCount.fetch_add(1,std::memory_order_relaxed)<48)SKSE::log::info("OWN_PROJECTILE_IMPACT projectile={:08X} base={:08X} target={:08X} actor={} point=({},{},{}) priorChain=preserved damage=UNVERIFIED",missile->GetFormID(),missile->GetProjectileBase()?missile->GetProjectileBase()->GetFormID():0,ref?ref->GetFormID():0,ref&&ref->GetFormType()==RE::FormType::ActorCharacter,point.x,point.y,point.z);
 }
 if(missile){
  auto* base=missile->GetProjectileBase();const auto it=std::find(forms.begin(),forms.end(),base);
  if(base&&it!=forms.end()){
   auto shooter=missile->GetProjectileRuntimeData().shooter.get();bool first=false;
   if(shooter&&shooter->GetFormID()==0x14){
    auto now=std::chrono::steady_clock::now();std::lock_guard guard(lock);
    std::erase_if(firstImpacts,[&](auto& p){return now-p.second>std::chrono::seconds(20);});
    const auto handle=missile->CreateRefHandle().native_handle();
    if(handle)first=firstImpacts.emplace(tttd::placementImpactKey(handle,base->GetFormID()),now).second;
   }
   if(first){
    const char* reason="actor_contact";const bool ok=(!ref||ref->GetFormType()!=RE::FormType::ActorCharacter)&&ground(missile,point,velocity,contact,reason);
    SKSE::log::info("DEPLOY_IMPACT kind={} accepted={} handle={:08X} reason={} point=({},{},{})",it-forms.begin(),ok,missile->CreateRefHandle().native_handle(),reason,point.x,point.y,point.z);
    if(ok&&accepted)accepted(static_cast<TurretKind>(it-forms.begin()),point,missile->GetParentCell()->GetFormID());
   }
  }
 }
 // Preserve the current chain (including POT) for every projectile, including ours.
 return original?original(missile,ref,point,velocity,contact,a,b):nullptr;
}
inline void install(std::array<RE::BGSProjectile*,4> projectiles,Callback callback){
 if(original){SKSE::log::warn("DEPLOY_HOOK already installed");return;}
 if(std::any_of(projectiles.begin(),projectiles.end(),[](auto* p){return p==nullptr;})){SKSE::log::error("DEPLOY_HOOK rejected missing form");return;}
 forms=projectiles;accepted=std::move(callback);
 REL::Relocation<std::uintptr_t> table{RE::VTABLE_MissileProjectile[0]};
 original=reinterpret_cast<Function*>(table.address())[0xBD];if(!original)return;
 original=reinterpret_cast<Function>(table.write_vfunc(0xBD,thunk));
 SKSE::log::info("DEPLOY_HOOK installed missile AddImpact slot=BD; chained previous={}",original!=nullptr);
}
inline void clear(){std::lock_guard guard(lock);firstImpacts.clear();}
}
