// Engine events and a bounded visual-body assist converge on one consumed swing.
struct WrenchSwing {bool active{},consumed{},power{},left{};float remaining{};Clock::time_point started{};} wrenchSwing;
std::atomic_bool wrenchDamageWindow{false};
#include "wrench_hit_scope.inl"
void applyWrenchHit(RE::ActorHandle target,bool power);
using ModValueFunction=void(*)(RE::ActorValueOwner*,RE::ACTOR_VALUE_MODIFIER,RE::ActorValue,float);
std::atomic<ModValueFunction> previousProxyModValue{};
void proxyModValue(RE::ActorValueOwner* owner,RE::ACTOR_VALUE_MODIFIER modifier,RE::ActorValue value,float delta){
 if(!approvedProxyDamage&&owner&&owner==wrenchHitValueOwner&&modifier==RE::ACTOR_VALUE_MODIFIER::kDamage&&value==RE::ActorValue::kHealth&&delta<0){++rejectedWrenchExtras;return;}
 if(auto prior=previousProxyModValue.load(std::memory_order_acquire))prior(owner,modifier,value,delta);
}
void installProxyValueGuard(RE::Actor* actor){
 if(previousProxyModValue.load())return;auto* values=actor?actor->AsActorValueOwner():nullptr;REL::Relocation<std::uintptr_t> table{RE::VTABLE_Character[5]};
 if(!values||*reinterpret_cast<std::uintptr_t*>(values)!=table.address()){SKSE::log::error("WRENCH_AV_GUARD table mismatch; not patched");return;}
 auto prior=reinterpret_cast<ModValueFunction*>(table.address())[6];if(!prior)return;previousProxyModValue.store(prior,std::memory_order_release);table.write_vfunc(6,proxyModValue);
 SKSE::log::info("WRENCH_AV_GUARD Character ActorValueOwner[5] slot=6 SE/AE verified");
}
void beginWrenchSwing(bool left){
 auto* player=RE::PlayerCharacter::GetSingleton();if(!ready||!player||player->IsDead())return;
 auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);if(!tool||player->GetEquippedObject(left)!=tool)return;
 auto now=Clock::now();if(wrenchSwing.active&&now-wrenchSwing.started<std::chrono::milliseconds(150))return;
 wrenchSwing={true,false,player->IsPowerAttacking(),left,1.f,now};wrenchDamageWindow=true;
 for(auto& slot:slots)if(auto actor=slot.proxy.get())installProxyValueGuard(actor.get());
 SKSE::log::info("WRENCH_SWING power={} left={} engineHit=true",wrenchSwing.power,left);
}
void tickWrench(RE::PlayerCharacter* player,float dt){
 if(!wrenchSwing.active){wrenchDamageWindow=false;return;}wrenchSwing.remaining-=dt;
 auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);
 if(wrenchSwing.remaining<=0||!tool||player->GetEquippedObject(wrenchSwing.left)!=tool){wrenchSwing.active=false;wrenchDamageWindow=false;return;}
 wrenchSwing.power=wrenchSwing.power||player->IsPowerAttacking();
 for(auto& slot:slots)if(auto actor=slot.proxy.get())installProxyValueGuard(actor.get());
 const float age=std::chrono::duration<float>(Clock::now()-wrenchSwing.started).count();
 if(wrenchSwing.consumed||age<.16f||age>.45f)return;
 // Short melee reach, actual visible body, forward sector and world-geometry LOS.
 // This fixes the small hidden actor collider without hitting through walls or at range.
 RE::ActorHandle nearest;float best=std::numeric_limits<float>::max();auto start=player->GetPosition()+RE::NiPoint3{0,0,60};
 const auto forward=RE::NiPoint3{std::sin(player->GetAngleZ()),std::cos(player->GetAngleZ()),0};
 for(auto& slot:slots){auto visual=slot.turret.get();auto actor=slot.proxy.get();if(!visual||!actor||slot.left<=0)continue;
  auto center=visual->GetPosition()+RE::NiPoint3{0,0,50};auto delta=center-start;const float horizontal=std::hypot(delta.x,delta.y);
  if(horizontal>175||std::abs(delta.z)>90||horizontal<1||(delta.x*forward.x+delta.y*forward.y)/horizontal<.7071f||!clear(player,start,center))continue;
  if(horizontal<best){best=horizontal;nearest=slot.proxy;}
 }
 if(nearest){SKSE::log::info("WRENCH_ASSIST reach={} power={}",best,wrenchSwing.power);applyWrenchHit(nearest,wrenchSwing.power);}
}
void applyWrenchHit(RE::ActorHandle target,bool power){
 if(!ready||!wrenchSwing.active||wrenchSwing.consumed)return;
 auto it=std::find_if(slots.begin(),slots.end(),[&](const Slot& s){return s.proxy==target&&s.left>0;});if(it==slots.end())return;
 wrenchSwing.consumed=true;auto ref=it->turret.get();const auto id=ref?ref->GetFormID():0;
 if(power){detonateTower(*it,"wrench_power");retire(*it);publish();SKSE::log::info("WRENCH_DISMANTLE turret={:08X} engineHit=true",id);return;}
 // One point per accepted normal swing, outside ordinary weapon scaling/resistance.
 // Leave a living maintenance target at >=1 HP so repairing it cannot kill it first.
 if(auto actor=it->proxy.get())if(auto* values=actor->AsActorValueOwner()){ApprovedProxyDamage allow;const float applied=std::min(1.f,std::max(0.f,health(*it)-1.f));if(applied>0)values->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kDamage,RE::ActorValue::kHealth,-applied);SKSE::log::info("WRENCH_FIXED_DAMAGE actor={:08X} applied={}",actor->GetFormID(),applied);}
 auto progress=currentGrowth();if(it->buff.apply(progress,false)){repairProxy(*it,progress);it->left=it->total=tttd::growth::lifetime(progress,it->kind);publish();SKSE::log::info("WRENCH_BUFF turret={:08X} damageBonus={} buffSeconds={} life={}",id,it->buff.amount,it->buff.left,it->left);}
 else SKSE::log::info("WRENCH_COOLDOWN turret={:08X} remaining={}",id,it->buff.wrenchCD);
}
struct WrenchHitSink:RE::BSTEventSink<RE::TESHitEvent>{
 RE::BSEventNotifyControl ProcessEvent(const RE::TESHitEvent* event,RE::BSTEventSource<RE::TESHitEvent>*)override{
  if(!event||!event->target||!event->cause||event->cause->GetFormID()!=0x14||event->projectile)return RE::BSEventNotifyControl::kContinue;
  auto* actor=event->target->As<RE::Actor>();auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);
  if(!actor||!tool||event->source!=tool->GetFormID()||!proxyActor(actor))return RE::BSEventNotifyControl::kContinue;
  auto handle=actor->GetHandle();const bool power=event->flags.any(RE::TESHitEvent::Flag::kPowerAttack);const auto generation=epoch.load();
  SKSE::GetTaskInterface()->AddTask([handle,power,generation]{if(generation==epoch)applyWrenchHit(handle,power);});return RE::BSEventNotifyControl::kContinue;
 }
} wrenchHitSink;
struct WrenchActionSink:RE::BSTEventSink<SKSE::ActionEvent>{
 RE::BSEventNotifyControl ProcessEvent(const SKSE::ActionEvent* event,RE::BSTEventSource<SKSE::ActionEvent>*)override{
  if(!event||event->type.get()!=SKSE::ActionEvent::Type::kWeaponSwing||event->actor!=RE::PlayerCharacter::GetSingleton())return RE::BSEventNotifyControl::kContinue;
  const bool left=event->slot.get()==SKSE::ActionEvent::Slot::kLeft;const auto generation=epoch.load();
  SKSE::GetTaskInterface()->AddTask([left,generation]{if(generation==epoch)beginWrenchSwing(left);});return RE::BSEventNotifyControl::kContinue;
 }
} wrenchActionSink;
// POT's HealthDamageProbeHook documents this exact three-argument ABI and flat slot.
// Preserve the prior hook for every actor and damage source outside a wrench swing.
using HealthDamageFunction=void(*)(RE::Actor*,RE::Actor*,float);
std::atomic<HealthDamageFunction> previousHealthDamage{};
void wrenchHealthDamage(RE::Actor* target,RE::Actor* attacker,float damage){
 const bool maintenance=ready.load(std::memory_order_acquire)&&wrenchDamageWindow.load(std::memory_order_acquire)&&attacker&&attacker->GetFormID()==0x14&&proxyActor(target);
 if(tttd::trace::processingProjectile&&target)tttd::trace::enqueue({1,tttd::trace::processingProjectile,target->GetFormID(),{},maintenance?0.f:damage,tttd::trace::processingHandle});
 // Legitimate enemy damage retains the original chain even during a player swing.
 if(auto prior=previousHealthDamage.load(std::memory_order_acquire)){if(maintenance)prior(target,attacker,0.f);else{ApprovedProxyDamage allow;prior(target,attacker,damage);}}
}
bool installWrenchDamageGuard(){
 if(previousHealthDamage.load())return true;REL::Relocation<std::uintptr_t> table{RE::VTABLE_Character[0]};
 auto prior=reinterpret_cast<HealthDamageFunction*>(table.address())[0x104];if(!prior)return false;
 previousHealthDamage.store(prior,std::memory_order_release);previousHealthDamage.store(reinterpret_cast<HealthDamageFunction>(table.write_vfunc(0x104,wrenchHealthDamage)),std::memory_order_release);
 SKSE::log::info("WRENCH_DAMAGE_GUARD Character slot=104 ABI=void(actor,attacker,float) SE/AE prior={}",previousHealthDamage.load()!=nullptr);return true;
}
