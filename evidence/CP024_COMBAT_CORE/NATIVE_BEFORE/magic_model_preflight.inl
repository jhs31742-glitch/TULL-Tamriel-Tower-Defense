// Main-thread, once per process. Hold engine-loaded prototypes so projectile resource creation
// is not racing the first request for an uncached private NIF. This adds no damage path or hook.
std::array<RE::NiPointer<RE::NiNode>,4> magicModelCache;
bool magicModelsAttempted{};
void prewarmMagicModels(){
 if(magicModelsAttempted)return;magicModelsAttempted=true;
 constexpr std::array paths{"meshes\\TTTD\\VFX\\FlameSpray.nif","meshes\\TTTD\\VFX\\IceLance.nif","meshes\\TTTD\\VFX\\MortarOrb.nif","meshes\\TTTD\\VFX\\FrostCharge.nif"};
 for(unsigned i=0;i<paths.size();++i){RE::BSModelDB::DBTraits::ArgsType args{};const auto result=RE::BSModelDB::Demand(paths[i],magicModelCache[i],args);
  SKSE::log::info("MAGIC_MODEL_PREFLIGHT path={} error={} root={} pixels=UNVERIFIED",paths[i],static_cast<std::int32_t>(result),bool(magicModelCache[i]));
 }
}
