// Main-thread combat adapters. No new vtable hooks or fixed runtime offsets.
bool proxyActor(RE::Actor* a){return a&&proxyBase&&a->GetActorBase()==proxyBase;}
// Actor creation goes through the engine's Papyrus PlaceAtMe path. The generic
// CreateReferenceAtLocation helper used in CP014 did not complete this actor safely.
template<class... Args> bool controllerDispatch(RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback,const char* name,Args... arguments){
 auto* vm=RE::BSScript::Internal::VirtualMachine::GetSingleton();auto* data=RE::TESDataHandler::GetSingleton();auto* quest=data?data->LookupForm<RE::TESQuest>(0x803,plugin):nullptr;if(!vm||!quest)return false;
 auto* policy=vm->GetObjectHandlePolicy();if(!policy)return false;const auto handle=policy->GetHandleForObject(static_cast<RE::VMTypeID>(RE::FormType::Quest),quest);RE::BSTSmartPointer<RE::BSScript::Object> object;
 if(!vm->FindBoundObject(handle,"TTTDController",object)||!object)return false;
 return vm->DispatchMethodCall(object,name,RE::MakeFunctionArguments(std::move(arguments)...),callback);
}
template<class... Args> bool controllerCall(const char* name,Args... arguments){return controllerDispatch({},name,std::move(arguments)...);}
tttd::budget::TauntGate tauntGate;
double tauntNow(){return std::chrono::duration<double>(Clock::now().time_since_epoch()).count();}
bool canExecuteTaunt(RE::StaticFunctionTag*,RE::Actor* enemy,RE::Actor* proxy,std::int32_t ticket){return ready&&enemy&&proxy&&tauntGate.accepts(ticket,enemy->GetFormID(),proxy->GetFormID(),epoch.load(),tauntNow());}
class TauntCompletion final:public RE::BSScript::IStackCallbackFunctor {
 std::int32_t ticket;
public:
 explicit TauntCompletion(std::int32_t value):ticket(value){}
 ~TauntCompletion() override{tauntGate.complete(ticket);}
 void operator()(RE::BSScript::Variable) override{tauntGate.complete(ticket);}
 void SetObject(const RE::BSTSmartPointer<RE::BSScript::Object>&) override{}
};
float health(const Slot& s){auto a=s.proxy.get();auto* values=a?a->AsActorValueOwner():nullptr;return values?std::max(0.f,values->GetActorValue(RE::ActorValue::kHealth)):0;}
bool setupProxy(Slot& s,RE::PlayerCharacter*){auto visual=s.turret.get();if(!proxyBase||!visual)return false;s.proxyPending=true;s.proxyWait=0;const bool queued=controllerCall("SpawnCombatProxy",visual.get(),proxyBase);SKSE::log::info("PROXY_REQUEST visual={:08X} queued={}",visual->GetFormID(),queued);return queued;}
void acceptCombatProxy(RE::StaticFunctionTag*,RE::TESObjectREFR* visual,RE::Actor* actor){
 if(!visual||!actor||!actor->GetFormID()){SKSE::log::error("PROXY_ACCEPT rejected incomplete actor");return;}auto vh=visual->CreateRefHandle();auto ah=actor->GetHandle();const auto generation=epoch.load();
 SKSE::GetTaskInterface()->AddTask([vh,ah,generation]{auto actor=ah.get();if(!actor)return;auto found=std::find_if(slots.begin(),slots.end(),[&](const Slot& s){return s.turret==vh&&s.proxyPending;});
 if(!proxyActor(actor.get())){SKSE::log::error("PROXY_ACCEPT rejected foreign actor={:08X}; actor untouched",actor->GetFormID());return;}
 if(generation==epoch&&ex::accept(vh,actor.get()))return;
 if(generation!=epoch||found==slots.end()){quarantineProxy(actor.get());return;}actor->SetActivationBlocked(true);actor->SetScale(.75f);found->proxy=ah;found->proxyPending=false;found->proxyWait=0;publishProxyInterfaces();installProxyEffectGuard(actor.get());SKSE::log::info("PROXY_ACCEPT actor={:08X} visual={:08X}",actor->GetFormID(),vh.get()?vh.get()->GetFormID():0);
 });
}
bool tickProxy(Slot& s,RE::PlayerCharacter* p,const tttd::growth::State& progress,float dt){
 if(s.proxyPending){s.proxyWait+=dt;return s.proxyWait<10;}auto a=s.proxy.get();auto visual=s.turret.get();if(!a||!visual||a->IsDead()||a->IsDisabled())return false;
 if(!a->Get3D()){s.proxyWait+=dt;return s.proxyWait<5;}
 if(!a->GetActorRuntimeData().currentProcess||!tttd::collision::collidable(a.get())){s.proxyWait+=dt;return s.proxyWait<10;}
 // Use Actor's virtual position adapter with controller update, not REFR-only placement.
 const auto anchor=visual->GetPosition();const float drift=length(a->GetPosition()-anchor);
 s.boundaryTick=std::max(0.f,s.boundaryTick-dt);
 a->SetPosition(anchor,true);if(auto* controller=a->GetCharController())controller->SetLinearVelocityImpl(RE::hkVector4(0,0,0,0));
 if(drift>2.f){if(s.boundaryTick<=0){SKSE::log::info("PROXY_REANCHOR actor={:08X} drift={} residual={}",a->GetFormID(),drift,length(a->GetPosition()-anchor));s.boundaryTick=1.f;}}
 a->Get3D()->SetAppCulled(true);
 if(!s.proxyFiltered){auto* initial=a->AsActorValueOwner();if(!initial)return false;s.maxHealth=tttd::growth::durability(progress,s.kind)*(panelSettings.durabilityPercent/100.f);initial->SetActorValue(RE::ActorValue::kHealth,s.maxHealth);initial->RestoreActorValue(RE::ActorValue::kHealth,s.maxHealth);s.lastHealth=health(s);s.proxyFiltered=true;auto* controller=a->GetCharController();if(controller)SKSE::log::info("PROXY_GEOMETRY offset={} extents=({},{},{}) center=({},{},{})",length(a->GetPosition()-visual->GetPosition()),controller->collisionBound.extents.x,controller->collisionBound.extents.y,controller->collisionBound.extents.z,controller->collisionBound.center.x,controller->collisionBound.center.y,controller->collisionBound.center.z);SKSE::log::info("PROXY_READY actor={:08X} hp={} scale={} position=({},{},{})",a->GetFormID(),s.maxHealth,a->GetScale(),a->GetPositionX(),a->GetPositionY(),a->GetPositionZ());}
 auto* values=a->AsActorValueOwner();if(!values)return false;
 const float maximum=tttd::growth::durability(progress,s.kind)*(panelSettings.durabilityPercent/100.f);
 if(std::abs(maximum-s.maxHealth)>.01f){const float damage=a->GetActorValueModifier(RE::ACTOR_VALUE_MODIFIER::kDamage,RE::ActorValue::kHealth);const float fraction=s.maxHealth>0?std::clamp(values->GetActorValue(RE::ActorValue::kHealth)/s.maxHealth,0.f,1.f):1.f;values->SetActorValue(RE::ActorValue::kHealth,maximum);values->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kDamage,RE::ActorValue::kHealth,-damage-(1-fraction)*maximum);s.maxHealth=maximum;}
 const float current=health(s);if(std::abs(current-s.lastHealth)>.05f){SKSE::log::info("TURRET_HP actor={:08X} before={} after={} max={}",a->GetFormID(),s.lastHealth,current,s.maxHealth);s.lastHealth=current;}if(current<=0)return false;
 return true;
}

void repairProxy(Slot& s,const tttd::growth::State& progress){auto a=s.proxy.get();auto* values=a?a->AsActorValueOwner():nullptr;if(!values||a->IsDead())return;const float current=health(s),amount=std::min(s.maxHealth-current,s.maxHealth*tttd::growth::repairFraction(progress));if(amount>0)values->RestoreActorValue(RE::ActorValue::kHealth,amount);SKSE::log::info("MAINTENANCE_REPAIR actor={:08X} before={} after={} fraction={}",a->GetFormID(),current,health(s),tttd::growth::repairFraction(progress));}
struct TauntRequest{RE::ActorHandle enemy,proxy;float age{};bool reported{};};
std::unordered_map<RE::FormID,TauntRequest> tauntRequests;
void tickTaunts(float elapsed){
 for(auto& [id,request]:tauntRequests){request.age+=elapsed;if(!request.reported&&request.age>=.4f){auto enemy=request.enemy.get();const bool matched=enemy&&enemy->GetActorRuntimeData().currentCombatTarget==request.proxy;SKSE::log::info("TAUNT_RESULT enemy={:08X} actualTargetMatched={} delay={}",id,matched,request.age);request.reported=true;}}
 std::erase_if(tauntRequests,[](const auto& item){return item.second.age>=2.f||!item.second.enemy.get()||!item.second.proxy.get();});
}
void tickFlameTaunt(Slot& slot,const tttd::growth::State& progress,float dt){
 slot.tauntTick-=dt;if(slot.tauntTick>0)return;slot.tauntTick=.5f;
 auto visual=slot.turret.get();auto proxy=slot.proxy.get();if(!visual||!proxy||!slot.proxyFiltered)return;
 auto radius=tttd::growth::profile(progress,slot.kind);radius.range=tttd::growth::tauntRange(progress);unsigned requests=0;
 std::vector<RE::ActorHandle> candidates;
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* candidate){
  if(valid(candidate,visual.get(),radius)&&candidate->GetActorRuntimeData().currentCombatTarget!=slot.proxy&&!tauntRequests.contains(candidate->GetFormID()))candidates.push_back(candidate->GetHandle());
  return RE::BSContainer::ForEachResult::kContinue;
 });
 // Rotate admission order when the VM cap is reached, rather than starving late actors.
 static std::size_t cursor{};const auto start=candidates.empty()?0:cursor%candidates.size();
 for(std::size_t offset=0;offset<candidates.size();++offset){const auto i=(start+offset)%candidates.size();auto candidate=candidates[i].get();if(!candidate)continue;
  auto ticket=tauntGate.reserve(candidate->GetFormID(),proxy->GetFormID(),epoch.load(),tauntNow());if(!ticket)continue;
  RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> done(new TauntCompletion(*ticket));
  if(controllerDispatch(done,"TauntCombatProxy",candidate.get(),proxy.get(),*ticket)){tauntRequests[candidate->GetFormID()]={candidate->GetHandle(),slot.proxy};++requests;cursor=i+1;}
  else tauntGate.complete(*ticket);
 }
 if(requests)SKSE::log::info("TAUNT_REQUEST count={} outstanding={} radius={} independentOfFireCone=true",requests,tauntGate.outstanding(),radius.range);
}
void flamePulse(Slot& s,const tttd::growth::State& progress,RE::PlayerCharacter* p,const RE::NiPoint3& origin,RE::NiPoint3 direction,float power){
 auto visual=s.turret.get();auto proxy=s.proxy.get();if(!visual||!proxy||!flameDamage)return;auto* caster=proxy->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant);if(!caster)return;const float norm=length(direction);if(norm<1)return;direction=direction*(1/norm);const auto profile=tttd::growth::profile(progress,s.kind);unsigned hits=0;
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* candidate){
  if(!valid(candidate,visual.get(),profile))return RE::BSContainer::ForEachResult::kContinue;RE::NiPoint3 point{};if(!visiblePoint(candidate,visual.get(),origin,profile,point))return RE::BSContainer::ForEachResult::kContinue;auto delta=point-origin;const float distance=length(delta);if(distance<=profile.range&&distance>0&&(delta.x*direction.x+delta.y*direction.y+delta.z*direction.z)/distance>=.9238795f){const float magnitude=profile.baseDamage/profile.shotsPerSecond*power;caster->CastSpellImmediate(flameDamage,true,candidate,1.f,false,magnitude,p);victims[candidate->GetFormID()]={Clock::now(),xp()};++hits;}
  return RE::BSContainer::ForEachResult::kContinue;
 });if(s.shot%12==0)SKSE::log::info("FLAME_PULSE hits={} phase={} damageRange={}",hits,s.flamePhase,profile.range);
}
