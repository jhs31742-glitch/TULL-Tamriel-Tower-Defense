// Only pointers obtained through the SDK's runtime-aware secondary-base accessors.
// Hooks never iterate the mutable main-thread slot array or recover Actor by an offset.
struct OwnedProxyInterfaces {RE::MagicTarget* magic{};RE::ActorValueOwner* values{};};
using ProxyInterfaces=std::array<OwnedProxyInterfaces,3>;
std::atomic<std::shared_ptr<const ProxyInterfaces>> ownedProxyInterfaces;
std::atomic_uint64_t rejectedProxyEffects{},rejectedWrenchExtras{};
thread_local unsigned approvedProxyDamage{};
struct ApprovedProxyDamage {ApprovedProxyDamage(){++approvedProxyDamage;}~ApprovedProxyDamage(){--approvedProxyDamage;}};
bool ownsMagicTarget(RE::MagicTarget* target){auto state=ownedProxyInterfaces.load(std::memory_order_acquire);return target&&state&&std::any_of(state->begin(),state->end(),[&](auto p){return p.magic==target;});}
bool ownsValueOwner(RE::ActorValueOwner* target){auto state=ownedProxyInterfaces.load(std::memory_order_acquire);return target&&state&&std::any_of(state->begin(),state->end(),[&](auto p){return p.values==target;});}
bool blocksProxyEffect(const RE::Effect* effect){
 if(!effect||!effect->baseEffect)return false;auto* base=effect->baseEffect;
 // Mechanical proxies do not accept movement/paralysis controls, even when a
 // mod omits Hostile/Detrimental. Scope remains the three owned MagicTargets.
 using AV=RE::ActorValue;using Archetype=RE::EffectArchetype;
 if(base->data.primaryAV==AV::kSpeedMult||base->data.secondaryAV==AV::kSpeedMult||base->data.primaryAV==AV::kParalysis||base->data.secondaryAV==AV::kParalysis||base->data.archetype==Archetype::kParalysis)return true;
 if(!base->IsHostile()&&!base->IsDetrimental())return false;
 // An instantaneous Health hit remains damageable. Lasting damage and status
 // effects (including dual Health/SpeedMult frost effects) are rejected as a unit.
 using A=RE::EffectArchetype;const auto& data=base->data;
 const bool health=data.primaryAV==RE::ActorValue::kHealth;
 const bool direct=data.archetype==A::kValueModifier||data.archetype==A::kAbsorb;
 const bool secondaryDamage=data.secondaryAV==RE::ActorValue::kHealth||data.secondaryAV==RE::ActorValue::kMagicka||data.secondaryAV==RE::ActorValue::kStamina||data.secondaryAV==RE::ActorValue::kNone;
 const bool dual=data.archetype==A::kDualValueModifier&&secondaryDamage;
 return effect->effectItem.duration>0||!health||(!direct&&!dual);
}
using AddTargetFunction=bool(*)(RE::MagicTarget*,RE::MagicTarget::AddTargetData&);
std::atomic<AddTargetFunction> previousAddTarget{};
bool proxyAddTarget(RE::MagicTarget* target,RE::MagicTarget::AddTargetData& data){
 if(ready.load(std::memory_order_acquire)&&ownsMagicTarget(target)&&blocksProxyEffect(data.effect)){++rejectedProxyEffects;return false;}
 auto prior=previousAddTarget.load(std::memory_order_acquire);return prior?prior(target,data):false;
}
// Guard the secondary table identities against the live, owned actor before installation.
bool installProxyEffectGuard(RE::Actor* actor){
 if(previousAddTarget.load())return true;
 auto* magic=actor?actor->GetMagicTarget():nullptr;REL::Relocation<std::uintptr_t> table{RE::VTABLE_Character[4]};
 if(!magic||*reinterpret_cast<std::uintptr_t*>(magic)!=table.address()){SKSE::log::error("PROXY_MAGIC_GUARD table mismatch; not patched");return false;}
 auto prior=reinterpret_cast<AddTargetFunction*>(table.address())[1];if(!prior)return false;
 previousAddTarget.store(prior,std::memory_order_release);table.write_vfunc(1,proxyAddTarget);
 SKSE::log::info("PROXY_MAGIC_GUARD Character MagicTarget[4] slot=1 SE/AE verified");return true;
}
void publishProxyInterfaces(){
 ProxyInterfaces next{};for(unsigned i=0;i<slots.size();++i)if(auto actor=slots[i].proxy.get())next[i]={actor->GetMagicTarget(),actor->AsActorValueOwner()};
 auto prior=ownedProxyInterfaces.load(std::memory_order_acquire);if(prior&&std::equal(prior->begin(),prior->end(),next.begin(),[](auto a,auto b){return a.magic==b.magic&&a.values==b.values;}))return;
 ownedProxyInterfaces.store(std::make_shared<const ProxyInterfaces>(next),std::memory_order_release);
}
