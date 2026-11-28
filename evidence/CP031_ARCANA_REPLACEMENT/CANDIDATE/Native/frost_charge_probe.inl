// TOAM EngineArtRequest precedent: the native tail does not return an effect pointer.
// Submission, ProcessLists acquisition, model readiness and visible pixels are separate states.
struct FrostChargeProbe {RE::ObjectRefHandle owner;float age{};RE::NiPointer<RE::ModelReferenceEffect> effect;};
std::vector<FrostChargeProbe> frostChargeProbes;
void submitFrostCharge(RE::TESObjectREFR* owner,RE::NiAVObject* muzzle){
 if(!owner||!muzzle||!frostChargeArt)return;
 using Apply=void(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool);
 static REL::Relocation<Apply> apply{REL::RelocationID(22289,22769)};
 apply(owner,frostChargeArt,.3f,nullptr,false,false,muzzle,false);
 if(frostChargeProbes.size()<8)frostChargeProbes.push_back({owner->CreateRefHandle()});
 SKSE::log::info("FROST_CHARGE_SUBMITTED owner={:08X} lifetime=0.3 pixels=UNVERIFIED",owner->GetFormID());
}
void tickFrostChargeProbes(float elapsed){
 if(frostChargeProbes.empty())return;
 for(auto& probe:frostChargeProbes)probe.age+=elapsed;
 if(auto* lists=RE::ProcessLists::GetSingleton())lists->ForEachModelEffect([&](RE::ModelReferenceEffect* effect){
  if(!effect||effect->finished||effect->artObject!=frostChargeArt)return RE::BSContainer::ForEachResult::kContinue;
  for(auto& probe:frostChargeProbes)if(!probe.effect&&effect->target==probe.owner){probe.effect.reset(effect);SKSE::log::info("FROST_CHARGE_ACQUIRED age={} has3D={} pixels=UNVERIFIED",probe.age,effect->Get3D()!=nullptr);break;}
  return RE::BSContainer::ForEachResult::kContinue;
 });
 for(auto& probe:frostChargeProbes){
  if(auto* root=probe.effect&&!probe.effect->finished?probe.effect->Get3D():nullptr){SKSE::log::info("FROST_CHARGE_MODEL_READY age={} attached={} hidden={} radius={} pixels=UNVERIFIED",probe.age,root->parent!=nullptr,root->GetAppCulled(),root->worldBound.radius);probe.age=2;}
  else if(probe.age>1.5f){SKSE::log::warn("FROST_CHARGE_TIMEOUT acquired={} finished={} age={}",bool(probe.effect),probe.effect?probe.effect->finished:false,probe.age);}
 }
 std::erase_if(frostChargeProbes,[](const auto& probe){return probe.age>1.5f||!probe.owner.get();});
}
