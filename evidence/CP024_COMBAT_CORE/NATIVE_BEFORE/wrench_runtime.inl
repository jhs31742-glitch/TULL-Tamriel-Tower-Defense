// Engine hit target and flags are authoritative. Do not run a second geometric hit volume.
struct WrenchSwing {bool active{},consumed{},power{},left{};float remaining{};Clock::time_point started{};} wrenchSwing;
std::atomic_bool wrenchDamageWindow{false};
void beginWrenchSwing(bool left){
 auto* player=RE::PlayerCharacter::GetSingleton();if(!ready||!player||player->IsDead())return;
 auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);if(!tool||player->GetEquippedObject(left)!=tool)return;
 auto now=Clock::now();if(wrenchSwing.active&&now-wrenchSwing.started<std::chrono::milliseconds(150))return;
 wrenchSwing={true,false,player->IsPowerAttacking(),left,1.f,now};wrenchDamageWindow=true;
 SKSE::log::info("WRENCH_SWING power={} left={} engineHit=true",wrenchSwing.power,left);
}
void tickWrench(RE::PlayerCharacter* player,float dt){
 if(!wrenchSwing.active){wrenchDamageWindow=false;return;}wrenchSwing.remaining-=dt;
 auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);
 if(wrenchSwing.remaining<=0||!tool||player->GetEquippedObject(wrenchSwing.left)!=tool){wrenchSwing.active=false;wrenchDamageWindow=false;}
}
void applyWrenchHit(RE::ActorHandle target,bool power){
 if(!ready||!wrenchSwing.active||wrenchSwing.consumed)return;
 auto it=std::find_if(slots.begin(),slots.end(),[&](const Slot& s){return s.proxy==target&&s.left>0;});if(it==slots.end())return;
 wrenchSwing.consumed=true;auto ref=it->turret.get();const auto id=ref?ref->GetFormID():0;
 if(power){retire(*it);publish();SKSE::log::info("WRENCH_DISMANTLE turret={:08X} engineHit=true",id);return;}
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
 if(auto prior=previousHealthDamage.load(std::memory_order_acquire))prior(target,attacker,maintenance?0.f:damage);
}
bool installWrenchDamageGuard(){
 if(previousHealthDamage.load())return true;REL::Relocation<std::uintptr_t> table{RE::VTABLE_Character[0]};
 auto prior=reinterpret_cast<HealthDamageFunction*>(table.address())[0x104];if(!prior)return false;
 previousHealthDamage.store(prior,std::memory_order_release);previousHealthDamage.store(reinterpret_cast<HealthDamageFunction>(table.write_vfunc(0x104,wrenchHealthDamage)),std::memory_order_release);
 SKSE::log::info("WRENCH_DAMAGE_GUARD Character slot=104 ABI=void(actor,attacker,float) SE/AE prior={}",previousHealthDamage.load()!=nullptr);return true;
}
