// Main-thread combat adapters. No new vtable hooks or fixed runtime offsets.
bool proxyActor(RE::Actor* a){return a&&proxyBase&&a->GetActorBase()==proxyBase;}
template<class T> bool actorMethod(RE::Actor* actor,const char* name,T argument){
 auto* vm=RE::BSScript::Internal::VirtualMachine::GetSingleton();if(!actor||!vm)return false;auto* policy=vm->GetObjectHandlePolicy();if(!policy)return false;
 auto handle=policy->GetHandleForObject(static_cast<RE::VMTypeID>(RE::FormType::ActorCharacter),actor);RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
 return vm->DispatchMethodCall(handle,"Actor",name,RE::MakeFunctionArguments(std::move(argument)),callback);
}
float health(const Slot& s){auto a=s.proxy.get();auto* values=a?a->AsActorValueOwner():nullptr;return values?std::max(0.f,values->GetActorValue(RE::ActorValue::kHealth)):0;}
bool setupProxy(Slot& s,RE::PlayerCharacter* p){
 if(!proxyBase)return false;auto visual=s.turret.get();if(!visual)return false;auto ref=p->PlaceObjectAtMe(proxyBase,false);auto* actor=ref?ref->As<RE::Actor>():nullptr;if(!actor)return false;
 s.proxy=actor->GetHandle();actor->SetActivationBlocked(true);actor->SetPosition(visual->GetPosition(),true);actor->SetAngle(visual->GetAngle());actor->Update3DPosition(true);actor->SetAlpha(0.f);
 auto* values=actor->AsActorValueOwner();if(!values)return false;s.maxHealth=tttd::growth::durability(currentGrowth(),s.kind)*(panelSettings.durabilityPercent/100.f);values->SetActorValue(RE::ActorValue::kHealth,s.maxHealth);values->RestoreActorValue(RE::ActorValue::kHealth,s.maxHealth);
 const bool frozen=actorMethod(actor,"SetDontMove",true),restrained=actorMethod(actor,"SetRestrained",true),teammate=actorMethod(actor,"SetPlayerTeammate",true);if(!frozen||!restrained||!teammate){SKSE::log::error("PROXY_SETUP dispatch failed dontMove={} restrained={} teammate={}",frozen,restrained,teammate);return false;}s.lastHealth=health(s);SKSE::log::info("PROXY_CREATED visual={:08X} actor={:08X} hp={}",visual->GetFormID(),actor->GetFormID(),s.maxHealth);return true;
}
bool passThroughController(RE::Actor* a){
 auto* cell=a->GetParentCell();auto* world=cell?cell->GetbhkWorld():nullptr;auto* controller=a->GetCharController();if(!controller||!world)return false;
 RE::BSWriteLockGuard guard(world->worldLock);RE::hkpCollidable* shape=nullptr;
 if(auto* body=controller->GetRigidBody())shape=body->GetCollidableRW();
 else if(auto* pc=skyrim_cast<RE::bhkCharProxyController*>(controller))if(auto* proxy=pc->GetCharacterProxy())if(proxy->shapePhantom)shape=proxy->shapePhantom->GetCollidableRW();
 if(!shape)return false;shape->broadPhaseHandle.collisionFilterInfo.SetCollisionLayer(RE::COL_LAYER::kBipedNoCC);return true;
}
bool tickProxy(Slot& s,RE::PlayerCharacter* p,const tttd::growth::State& progress,float dt){
 auto a=s.proxy.get();auto visual=s.turret.get();if(!a||!visual||a->IsDead()||a->IsDisabled())return false;
 if(!a->Get3D()){s.proxyWait+=dt;return s.proxyWait<5;}
 a->Get3D()->SetAppCulled(true);if(!s.proxyFiltered){s.proxyFiltered=passThroughController(a.get());s.proxyWait+=dt;if(s.proxyFiltered)SKSE::log::info("PROXY_FILTER actor={:08X} layer=BipedNoCC enemyBoundary=kinematic",a->GetFormID());else if(s.proxyWait>5){SKSE::log::error("PROXY_FILTER unavailable; retiring tower");return false;}}
 auto* values=a->AsActorValueOwner();if(!values)return false;
 const float maximum=tttd::growth::durability(progress,s.kind)*(panelSettings.durabilityPercent/100.f);
 if(std::abs(maximum-s.maxHealth)>.01f){const float damage=a->GetActorValueModifier(RE::ACTOR_VALUE_MODIFIER::kDamage,RE::ActorValue::kHealth);const float fraction=s.maxHealth>0?std::clamp(values->GetActorValue(RE::ActorValue::kHealth)/s.maxHealth,0.f,1.f):1.f;values->SetActorValue(RE::ActorValue::kHealth,maximum);values->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kDamage,RE::ActorValue::kHealth,-damage-(1-fraction)*maximum);s.maxHealth=maximum;}
 const float current=health(s);if(std::abs(current-s.lastHealth)>.05f){SKSE::log::info("TURRET_HP actor={:08X} before={} after={} max={}",a->GetFormID(),s.lastHealth,current,s.maxHealth);s.lastHealth=current;}if(current<=0)return false;
 s.boundaryTick-=dt;if(s.boundaryTick>0)return true;s.boundaryTick=.1f;
 const auto center=visual->GetPosition();if(length(a->GetPosition()-center)>5){a->SetPosition(center,true);a->Update3DPosition(true);}
 // All character controllers pass the proxy capsule. Only hostile NPCs receive a
 // small main-thread kinematic boundary; player/teammates/allies are never moved.
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* enemy){
  if(!enemy||enemy==p||proxyActor(enemy)||enemy->IsDead()||enemy->IsPlayerTeammate()||!enemy->Get3D()||enemy->GetParentCell()!=visual->GetParentCell()||!enemy->IsHostileToActor(p))return RE::BSContainer::ForEachResult::kContinue;
  auto point=enemy->GetPosition(),d=point-center;const float radius=96.f,dist=std::hypot(d.x,d.y);if(std::abs(d.z)<100&&dist<radius){if(dist<.01f){d.x=1;d.y=0;}const float scale=radius/std::max(.01f,std::hypot(d.x,d.y));auto outside=point;outside.x=center.x+d.x*scale;outside.y=center.y+d.y*scale;if(clear(enemy,point+RE::NiPoint3{0,0,40},outside+RE::NiPoint3{0,0,40})){enemy->SetPosition(outside,true);enemy->Update3DPosition(true);}}
  return RE::BSContainer::ForEachResult::kContinue;
 });return true;
}
void repairProxy(Slot& s,const tttd::growth::State& progress){auto a=s.proxy.get();auto* values=a?a->AsActorValueOwner():nullptr;if(!values||a->IsDead())return;const float current=health(s),amount=std::min(s.maxHealth-current,s.maxHealth*tttd::growth::repairFraction(progress));if(amount>0)values->RestoreActorValue(RE::ActorValue::kHealth,amount);SKSE::log::info("MAINTENANCE_REPAIR actor={:08X} before={} after={} fraction={}",a->GetFormID(),current,health(s),tttd::growth::repairFraction(progress));}
void flamePulse(Slot& s,const tttd::growth::State& progress,RE::PlayerCharacter* p,const RE::NiPoint3& origin,RE::NiPoint3 direction,float power){
 auto visual=s.turret.get();auto proxy=s.proxy.get();if(!visual||!proxy||!flameDamage)return;auto* caster=p->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant);if(!caster)return;const float norm=length(direction);if(norm<1)return;direction=direction*(1/norm);const auto profile=tttd::growth::profile(progress,s.kind);unsigned hits=0,taunts=0;
 auto tauntProfile=profile;tauntProfile.range=std::max(profile.range,tttd::growth::tauntRange(progress));
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* candidate){
  if(!valid(candidate,visual.get(),tauntProfile))return RE::BSContainer::ForEachResult::kContinue;auto point=aimpoint(candidate),delta=point-origin;const float distance=length(delta);if(distance<=profile.range&&distance>0&&(delta.x*direction.x+delta.y*direction.y+delta.z*direction.z)/distance>=.9238795f&&clear(visual.get(),origin,point)){const float magnitude=profile.baseDamage/profile.shotsPerSecond*power;caster->CastSpellImmediate(flameDamage,false,candidate,1.f,false,magnitude,p);victims[candidate->GetFormID()]={Clock::now(),xp()};++hits;}
  if(length(candidate->GetPosition()-visual->GetPosition())<=tttd::growth::tauntRange(progress)&&candidate->GetActorRuntimeData().currentCombatTarget!=s.proxy){if(actorMethod(candidate,"StartCombat",proxy.get()))++taunts;}
  return RE::BSContainer::ForEachResult::kContinue;
 });if(s.shot%12==0)SKSE::log::info("FLAME_PULSE hits={} taunts={} phase={} radius={}",hits,taunts,s.flamePhase,tttd::growth::tauntRange(progress));
}
