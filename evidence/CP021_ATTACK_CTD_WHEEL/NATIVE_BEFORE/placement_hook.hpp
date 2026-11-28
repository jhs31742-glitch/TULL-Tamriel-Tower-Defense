#pragma once
#include <RE/Skyrim.h>
#include <SKSE/SKSE.h>
#include <mutex>
#include <unordered_map>
#include <chrono>
#include <functional>
#include "turret_profiles.hpp"
namespace tttd::placement {
using Callback=std::function<void(TurretKind,const RE::NiPoint3&,RE::FormID)>;
inline Callback accepted;
using CombatSafety=bool(*)(RE::MissileProjectile*,RE::TESObjectREFR*);
inline CombatSafety ignoreFriendlyImpact{};
inline std::array<RE::BGSProjectile*,4> forms{};
inline std::mutex lock;
inline std::unordered_map<RE::FormID,std::chrono::steady_clock::time_point> firstImpacts;
using Function=void (*)(RE::MissileProjectile*,RE::TESObjectREFR*,const RE::NiPoint3&,const RE::NiPoint3&,RE::hkpCollidable*,std::int32_t,std::uint32_t);
inline Function original{};
using ArrowFunction=void(*)(RE::ArrowProjectile*,RE::TESObjectREFR*,const RE::NiPoint3&,const RE::NiPoint3&,RE::hkpCollidable*,std::int32_t,std::uint32_t);
inline ArrowFunction originalArrow{};
inline void arrowThunk(RE::ArrowProjectile* arrow,RE::TESObjectREFR* ref,const RE::NiPoint3& point,const RE::NiPoint3& velocity,RE::hkpCollidable* contact,std::int32_t a,std::uint32_t b){
 if(ignoreFriendlyImpact&&ignoreFriendlyImpact(arrow,ref))return;
 if(originalArrow)originalArrow(arrow,ref,point,velocity,contact,a,b);
}
inline void installArrowSafety(){
 if(originalArrow)return;REL::Relocation<std::uintptr_t> table{RE::VTABLE_ArrowProjectile[0]};
 originalArrow=reinterpret_cast<ArrowFunction*>(table.address())[0xBD];if(!originalArrow)return;
 originalArrow=reinterpret_cast<ArrowFunction>(table.write_vfunc(0xBD,arrowThunk));
 SKSE::log::info("ARROW_SAFETY AddImpact slot=BD; separate derived vtable; prior={}",originalArrow!=nullptr);
}
inline bool finite(RE::NiPoint3 p){return std::isfinite(p.x)&&std::isfinite(p.y)&&std::isfinite(p.z);}
inline bool ground(RE::MissileProjectile* missile,RE::NiPoint3 point,RE::NiPoint3 incoming,RE::hkpCollidable* contact){
 if(!contact||!finite(point)||!finite(incoming))return false;
 const auto contactLayer=contact->GetCollisionLayer();using L=RE::COL_LAYER;
 if(contactLayer==L::kBiped||contactLayer==L::kCharController||contactLayer==L::kDeadBip||contactLayer==L::kBipedNoCC||contactLayer==L::kWater||contactLayer==L::kTrigger||contactLayer==L::kNonCollidable)return false;
 const float magnitude=std::sqrt(incoming.x*incoming.x+incoming.y*incoming.y+incoming.z*incoming.z);
 if(magnitude<.01f)return false;
 auto* cell=missile->GetParentCell();auto* physics=cell?cell->GetbhkWorld():nullptr;auto* world=physics?physics->GetWorld1():nullptr;
 auto* base=missile->GetProjectileBase();if(!world||!base)return false;
 const auto layer=base->data.collisionLayer?base->data.collisionLayer->collisionIdx:static_cast<std::uint32_t>(RE::COL_LAYER::kSpell);
 if(layer>0x7f)return false;
 // POT Siege: the callback argument points opposite to the verified travel axis.
 const auto direction=incoming*(-1.f/magnitude),from=point-direction*16.f,to=point+direction*16.f;
 const float scale=RE::bhkWorld::GetWorldScale();RE::hkpWorldRayCastInput input{};
 input.from=RE::hkVector4(from.x*scale,from.y*scale,from.z*scale,0);input.to=RE::hkVector4(to.x*scale,to.y*scale,to.z*scale,0);
 input.enableShapeCollectionFilter=true;input.filterInfo.filter=(missile->GetCollisionGroup()<<16)|layer;
 RE::hkpWorldRayCastOutput out{};{RE::BSReadLockGuard guard(physics->worldLock);world->CastRay(input,out);}
 if(!out.HasHit()||out.rootCollidable!=contact||!std::isfinite(out.hitFraction)||out.hitFraction<0||out.hitFraction>1)return false;
 alignas(16)float normal[4];_mm_storeu_ps(normal,out.normal.quad);
 const auto hit=from+(to-from)*out.hitFraction,delta=hit-point;
 return std::isfinite(normal[2])&&normal[2]>=.70710678f&&delta.x*delta.x+delta.y*delta.y+delta.z*delta.z<=64.f;
}
inline void thunk(RE::MissileProjectile* missile,RE::TESObjectREFR* ref,const RE::NiPoint3& point,const RE::NiPoint3& velocity,RE::hkpCollidable* contact,std::int32_t a,std::uint32_t b){
 if(ignoreFriendlyImpact&&ignoreFriendlyImpact(missile,ref))return;
 if(missile){
  auto* base=missile->GetProjectileBase();const auto it=std::find(forms.begin(),forms.end(),base);
  if(base&&it!=forms.end()){
   auto shooter=missile->GetProjectileRuntimeData().shooter.get();bool first=false;
   if(shooter&&shooter->GetFormID()==0x14){
    auto now=std::chrono::steady_clock::now();std::lock_guard guard(lock);
    std::erase_if(firstImpacts,[&](auto& p){return now-p.second>std::chrono::seconds(20);});
    first=firstImpacts.emplace(missile->GetFormID(),now).second;
   }
   if(first){
    const bool ok=(!ref||ref->GetFormType()!=RE::FormType::ActorCharacter)&&ground(missile,point,velocity,contact);
    SKSE::log::info("DEPLOY_IMPACT kind={} accepted={} point=({},{},{})",it-forms.begin(),ok,point.x,point.y,point.z);
    if(ok&&accepted)accepted(static_cast<TurretKind>(it-forms.begin()),point,missile->GetParentCell()->GetFormID());
   }
  }
 }
 // Preserve the current chain (including POT) for every projectile, including ours.
 original(missile,ref,point,velocity,contact,a,b);
}
inline void install(std::array<RE::BGSProjectile*,4> projectiles,Callback callback){
 if(original){SKSE::log::warn("DEPLOY_HOOK already installed");return;}
 if(std::any_of(projectiles.begin(),projectiles.end(),[](auto* p){return p==nullptr;})){SKSE::log::error("DEPLOY_HOOK rejected missing form");return;}
 forms=projectiles;accepted=std::move(callback);
 REL::Relocation<std::uintptr_t> table{RE::VTABLE_MissileProjectile[0]};
 original=reinterpret_cast<Function>(table.write_vfunc(0xBD,thunk));
 SKSE::log::info("DEPLOY_HOOK installed missile AddImpact slot=BD; chained previous={}",original!=nullptr);
}
inline void clear(){std::lock_guard guard(lock);firstImpacts.clear();}
}
