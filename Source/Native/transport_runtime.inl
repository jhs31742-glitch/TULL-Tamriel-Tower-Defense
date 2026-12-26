// One post-model-initialization correction. Never reset distance each frame or
// apply fallback damage: native collision and resistance retain damage ownership.
namespace transport {
struct Pending {RE::ProjectileHandle handle;RE::NiPoint3 origin,velocity;float budget{},gravity{},age{},damage{};tttd::TurretKind kind;bool ready{};};
std::vector<Pending> pending;
struct FlightVisual{RE::ProjectileHandle handle;float age{};bool logged{};};std::vector<FlightVisual> mortarVisuals;
void clear(){pending.clear();mortarVisuals.clear();}
void watch(RE::ProjectileHandle handle,tttd::TurretKind kind,RE::NiPoint3 origin,RE::NiPoint3 velocity,float budget,float gravity,float damage){
 if(pending.size()<64)pending.push_back({handle,origin,velocity,budget,gravity,0,damage,kind});
 else SKSE::log::warn("TRANSPORT_CAP limit=64");
 if(kind==tttd::TurretKind::Howitzer&&mortarVisuals.size()<64)mortarVisuals.push_back({handle});
}
void tick(float dt){
 for(auto& visual:mortarVisuals){visual.age+=dt;auto p=visual.handle.get();if(!p)continue;const auto& state=p->GetProjectileRuntimeData();
  if(state.flags.any(RE::Projectile::Flags::kDestroyed,RE::Projectile::Flags::kProcessedImpacts))continue;
  auto* root=p->Get3D();auto* axis=root?root->GetObjectByName("AS_CirclePose"):nullptr;auto frame=tttd::artFlightFrame(state.linearVelocity);
  if(!axis||!axis->parent||!frame)continue;RE::NiTransform desired;desired.translate=p->GetPosition();desired.rotate=*frame;desired.scale=axis->world.scale;
  if(auto local=tttd::artLocalPose(axis->parent->world,desired)){axis->local=*local;RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);root->UpdateWorldBound();
   if(!visual.logged){visual.logged=true;SKSE::log::info("MORTAR_VISUAL_AXIS ref={:08X} velocity={},{},{} physics_unchanged=true",p->GetFormID(),state.linearVelocity.x,state.linearVelocity.y,state.linearVelocity.z);}}
 }
 std::erase_if(mortarVisuals,[](const auto& s){auto p=s.handle.get();return s.age>12||!p||p->GetProjectileRuntimeData().flags.any(RE::Projectile::Flags::kDestroyed,RE::Projectile::Flags::kProcessedImpacts);});
 for(auto& s:pending){s.age+=dt;auto p=s.handle.get();if(!p){s.age=2;continue;}auto& d=p->GetProjectileRuntimeData();
  if(!p->Get3D()||!d.flags.all(RE::Projectile::Flags::kInited)||d.flags.any(RE::Projectile::Flags::kDestroyed,RE::Projectile::Flags::kProcessedImpacts))continue;
  if(s.ready){
   if(!d.flags.all(RE::Projectile::Flags::kMoved))continue;
   const float before=d.distanceMoved;auto corrected=tttd::initialTravelAccounting(before,length(p->GetPosition()-s.origin),std::hypot(s.velocity.x,s.velocity.y),s.velocity.z,s.gravity,d.livingTime);
   if(corrected)d.distanceMoved=*corrected;
   SKSE::log::debug("MORTAR_INITIAL_TRAVEL ref={:08X} life={} movedBefore={} movedAfter={} corrected={} range={} physical=({},{},{}) once=true",p->GetFormID(),d.livingTime,before,d.distanceMoved,bool(corrected),d.range,p->GetPositionX(),p->GetPositionY(),p->GetPositionZ());s.age=2;continue;
  }
  const float before=d.range,beforeSpeed=p->GetSpeed(),beforeDamage=d.weaponDamage;
  // User traces prove pre-ready range changes. Restore the recorded budget once
  // after model preparation; retain distance already consumed by the engine.
  if(!tttd::restoreFlightState(p.get(),s.velocity,s.budget,s.gravity,s.damage,s.kind==tttd::TurretKind::Rapid)){SKSE::log::warn("TRANSPORT_READY invalid flight state ref={:08X}",p->GetFormID());s.age=2;continue;}
  SKSE::log::debug("TRANSPORT_READY ref={:08X} handle={:08X} kind={} age={} life={} rangeBefore={} rangeAfter={} moved={} speedBefore={} speedAfter={} damageBefore={} damageAfter={} once=true",p->GetFormID(),s.handle.native_handle(),unsigned(s.kind),s.age,d.livingTime,before,d.range,d.distanceMoved,beforeSpeed,p->GetSpeed(),beforeDamage,d.weaponDamage);
  if(s.kind==tttd::TurretKind::Howitzer)s.ready=true;else s.age=2;
 }
 std::erase_if(pending,[](const auto& s){return s.age>=1.5f;});
}
}
