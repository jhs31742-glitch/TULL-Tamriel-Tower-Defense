// Called only on the game thread, before releasing the tower. Visuals never apply damage.
void detonateTower(Slot& s,const char* cause){
 if(!tttd::action::explodes(cause)||!s.owned||s.detonated||!s.proxyFiltered)return;
 const auto startBlast=Clock::now();
 auto visual=s.turret.get();auto* player=RE::PlayerCharacter::GetSingleton();if(!visual||!player)return;
 s.detonated=true;auto progress=currentGrowth();auto profile=tttd::growth::profile(progress,s.kind);
 auto skill=trackedSkills(player);float attack=profile.baseDamage;
 if(s.kind==tttd::TurretKind::Heavy)attack/=profile.shotsPerSecond;
 attack*=skill?skill->multiplier:1.f;attack*=s.buff.multiplier()*(panelSettings.damagePercent/100.f);
 const float damage=tttd::detonationDamage(attack,s.maxHealth);auto center=visual->GetPosition();auto origin=center+RE::NiPoint3{0,0,35};
 unsigned hits=0,hostiles=0,outside=0,occluded=0;float nearest=std::numeric_limits<float>::max();
 const float radius=std::string_view(cause)=="wheel_f"?tttd::growth::blastRadius(progress):tttd::detonationRadius;
 profile.range=30000.f;profile.trajectory=tttd::Trajectory::Direct;
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* target){
  if(!valid(target,visual.get(),profile))return RE::BSContainer::ForEachResult::kContinue;
  ++hostiles;const float distance=length(target->GetPosition()-center);nearest=std::min(nearest,distance);
  if(distance>radius){++outside;return RE::BSContainer::ForEachResult::kContinue;}
  if(!clear(visual.get(),origin,aimpoint(target))){++occluded;return RE::BSContainer::ForEachResult::kContinue;}
  if(auto* av=target->AsActorValueOwner()){
   const float before=av->GetActorValue(RE::ActorValue::kHealth);
   // Blast is an immediate, non-elemental health hit. Do not reuse the flame
   // spell's duration/fire resistance path or infer damage from a later tick.
   av->DamageActorValue(RE::ActorValue::kHealth,damage);
   const float after=av->GetActorValue(RE::ActorValue::kHealth);
   target->HandleHealthDamage(player,-damage);
   victims[target->GetFormID()]={Clock::now(),xp()};++hits;
   SKSE::log::info("TURRET_BLAST_DAMAGE target={:08X} requested={} before={} after={} applied={} distance={} radius={} route=DamageActorValue",target->GetFormID(),damage,before,after,before-after,distance,radius);
  }return RE::BSContainer::ForEachResult::kContinue;
 });
 // The cell owns the explosion after tower retirement; EXPL also owns its sounds.
 const auto startFx=Clock::now();
 approvedVfx::blast(visual.get(),origin,std::string_view(cause)=="wheel_f");
 const auto endFx=Clock::now();
 if(endFx-startBlast>std::chrono::milliseconds(4))
  SKSE::log::info("BLAST_COST scanDamageMs={} fxRequestMs={}",std::chrono::duration<double,std::milli>(startFx-startBlast).count(),std::chrono::duration<double,std::milli>(endFx-startFx).count());
 SKSE::log::info("TURRET_DETONATE cause={} kind={} radius={} attack={} maxHP={} damage={} hits={} hostiles={} outside={} occluded={} nearestHostile={}",cause,static_cast<unsigned>(s.kind),radius,attack,s.maxHealth,damage,hits,hostiles,outside,occluded,hostiles?nearest:-1.f);
}
void detonateFleet(){for(unsigned i=0;i<slots.size();++i){auto& s=slots[i];if(s.turret.get()&&s.left>0&&chargeTickets[i]<0){detonateTower(s,"wheel_f");retire(s);}}publish();}
