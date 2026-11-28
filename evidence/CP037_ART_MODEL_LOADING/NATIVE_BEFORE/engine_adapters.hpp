#pragma once
#include <RE/Skyrim.h>
#include <optional>
#include <cmath>
#include "turret_math.hpp"
#include "skill_history.hpp"

namespace tttd {
template<class ProjectileType>
bool setLaunchVelocity(ProjectileType* projectile,const RE::NiPoint3& velocity,float speedLimit=3000.f){
 if(!projectile||!std::isfinite(velocity.x)||!std::isfinite(velocity.y)||!std::isfinite(velocity.z))return false;
 const float desired=std::sqrt(velocity.x*velocity.x+velocity.y*velocity.y+velocity.z*velocity.z),current=projectile->GetSpeed();
 auto& data=projectile->GetProjectileRuntimeData();
 if(!std::isfinite(desired)||desired<1||desired>speedLimit||!std::isfinite(current)||current<1||!std::isfinite(data.speedMult)||data.speedMult<=0)return false;
 data.speedMult*=desired/current;data.linearVelocity=velocity;return true;
}
struct SkillDamage {float smithing,enchanting,multiplier;};
// Complete an owned launch after engine model preparation. Keep the engine's
// elapsed time and travelled distance; do not turn misses into direct damage.
template<class ProjectileType>
bool restoreFlightState(ProjectileType* p,RE::NiPoint3 initial,float budget,float gravity,float damage,bool rapid){
 if(!p||!std::isfinite(budget)||budget<=0||!std::isfinite(gravity)||gravity<0||!std::isfinite(damage)||damage<0)return false;
 auto& d=p->GetProjectileRuntimeData();if(!std::isfinite(d.livingTime)||d.livingTime<0)return false;
 initial.z-=gravity*d.livingTime;if(!setLaunchVelocity(p,initial,45000.f))return false;
 d.range=budget;if(rapid)d.weaponDamage=damage;return true;
}
// ActorValueOwner is a runtime-varying subobject, not Actor's primary vtable.
// Keep this template independently testable with a receiver that forbids direct AV calls.
template<class ActorType>
std::optional<SkillDamage> readSkillDamage(ActorType* actor) {
 if(!actor)return {};
 auto* values=actor->AsActorValueOwner();if(!values)return {};
 const float smithing=values->GetActorValue(RE::ActorValue::kSmithing);
 const float enchanting=values->GetActorValue(RE::ActorValue::kEnchanting);
 if(!std::isfinite(smithing)||!std::isfinite(enchanting))return {};
 return SkillDamage{smithing,enchanting,damageMultiplier(smithing,enchanting)};
}

template<class ActorType>
std::optional<SkillDamage> observeBaseSkills(ActorType* actor,SkillHistory& history){
 if(!actor)return {};auto* values=actor->AsActorValueOwner();if(!values)return {};
 if(!history.observe(values->GetBaseActorValue(RE::ActorValue::kSmithing),values->GetBaseActorValue(RE::ActorValue::kEnchanting)))return {};
 return SkillDamage{history.smithing,history.enchanting,damageMultiplier(history.smithing,history.enchanting)};
}
// TOAM S03-R11 audited both exact supported runtimes: handle*, scalar X/Y/Z.
// The SDK's SetPosition(NiPoint3) wrapper marshals a different Win64 ABI.
using PositionedSoundFunction=bool (*)(RE::BSSoundHandle*,float,float,float);
inline bool positionSound(RE::BSSoundHandle& handle,const RE::NiPoint3& point,PositionedSoundFunction function) {
 if(!function||!std::isfinite(point.x)||!std::isfinite(point.y)||!std::isfinite(point.z))return false;
 return function(std::addressof(handle),point.x,point.y,point.z);
}
}
