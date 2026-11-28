// One post-model-initialization correction. Never reset distance each frame or
// apply fallback damage: native collision and resistance retain damage ownership.
namespace transport {
struct Pending {RE::ProjectileHandle handle;RE::NiPoint3 origin,velocity;float budget{},gravity{},age{},damage{};tttd::TurretKind kind;};
std::vector<Pending> pending;
void clear(){pending.clear();}
void watch(RE::ProjectileHandle handle,tttd::TurretKind kind,RE::NiPoint3 origin,RE::NiPoint3 velocity,float budget,float gravity,float damage){
 if(pending.size()<64)pending.push_back({handle,origin,velocity,budget,gravity,0,damage,kind});
 else SKSE::log::warn("TRANSPORT_CAP limit=64");
}
void tick(float dt){
 for(auto& s:pending){s.age+=dt;auto p=s.handle.get();if(!p){s.age=2;continue;}auto& d=p->GetProjectileRuntimeData();
  if(!p->Get3D()||!d.flags.all(RE::Projectile::Flags::kInited)||d.flags.any(RE::Projectile::Flags::kDestroyed,RE::Projectile::Flags::kProcessedImpacts))continue;
  const float before=d.range,beforeSpeed=p->GetSpeed(),beforeDamage=d.weaponDamage;
  // User traces prove pre-ready range changes. Restore the recorded budget once
  // after model preparation; retain distance already consumed by the engine.
  if(!tttd::restoreFlightState(p.get(),s.velocity,s.budget,s.gravity,s.damage,s.kind==tttd::TurretKind::Rapid)){SKSE::log::warn("TRANSPORT_READY invalid flight state ref={:08X}",p->GetFormID());s.age=2;continue;}
  SKSE::log::info("TRANSPORT_READY ref={:08X} handle={:08X} kind={} age={} life={} rangeBefore={} rangeAfter={} moved={} speedBefore={} speedAfter={} damageBefore={} damageAfter={} once=true",p->GetFormID(),s.handle.native_handle(),unsigned(s.kind),s.age,d.livingTime,before,d.range,d.distanceMoved,beforeSpeed,p->GetSpeed(),beforeDamage,d.weaponDamage);
  s.age=2;
 }
 std::erase_if(pending,[](const auto& s){return s.age>=1.5f;});
}
}
