// Same melee callsite audited in Magicka Blade, with its two distinct flat ABIs.
// This wraps the captured chain; it never edits another plugin's code or HitData.
thread_local RE::ActorValueOwner* wrenchHitValueOwner{};
RE::TESObjectWEAP* guardedWrench{};
struct WrenchHitScope {
 RE::ActorValueOwner* previous=wrenchHitValueOwner;
 WrenchHitScope(RE::Actor* target,RE::Actor* attacker,RE::TESObjectWEAP* weapon){
  wrenchHitValueOwner=ready.load(std::memory_order_acquire)&&target&&attacker&&attacker->IsPlayerRef()&&guardedWrench&&weapon==guardedWrench&&ownsValueOwner(target->AsActorValueOwner())?target->AsActorValueOwner():nullptr;
 }
 ~WrenchHitScope(){wrenchHitValueOwner=previous;}
};
using WrenchHitSE=void(*)(RE::ScriptEventSourceHolder*,RE::NiPointer<RE::TESObjectREFR>&,RE::NiPointer<RE::TESObjectREFR>&,RE::FormID,RE::FormID,RE::HitData&);
using WrenchHitAE=void(*)(RE::AIProcess*,RE::HitData&);
WrenchHitSE previousWrenchHitSE{};WrenchHitAE previousWrenchHitAE{};
void wrenchHitSE(RE::ScriptEventSourceHolder* holder,RE::NiPointer<RE::TESObjectREFR>& target,RE::NiPointer<RE::TESObjectREFR>& attacker,RE::FormID source,RE::FormID projectile,RE::HitData& data){
 WrenchHitScope scope(target?target->As<RE::Actor>():nullptr,attacker?attacker->As<RE::Actor>():nullptr,projectile?nullptr:data.weapon);
 if(previousWrenchHitSE)previousWrenchHitSE(holder,target,attacker,source,projectile,data);
}
void wrenchHitAE(RE::AIProcess* process,RE::HitData& data){
 auto attacker=data.aggressor.get();WrenchHitScope scope(process?process->GetUserData():nullptr,attacker.get(),data.weapon);
 if(previousWrenchHitAE)previousWrenchHitAE(process,data);
}
SKSE::Trampoline wrenchHitTrampoline{"TTTDWrenchHitScope"};
bool installWrenchHitScope(){
 if(previousWrenchHitSE||previousWrenchHitAE)return true;
 guardedWrench=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);
 static REL::Relocation<std::uintptr_t> entry{REL::RelocationID(37633,38586)};
 const auto address=entry.address()+REL::VariantOffset(0x16A,0xFA,0).offset();
 // Allow the normal E8 call and existing E8 trampoline chains, reject other edits.
 if(*reinterpret_cast<const std::uint8_t*>(address)!=0xE8){SKSE::log::error("WRENCH_HIT_SCOPE unknown callsite opcode; skipped");return false;}
 std::int32_t displacement{};std::memcpy(&displacement,reinterpret_cast<const void*>(address+1),4);const auto destination=address+5+displacement;
 MEMORY_BASIC_INFORMATION memory{};constexpr DWORD executable=PAGE_EXECUTE|PAGE_EXECUTE_READ|PAGE_EXECUTE_READWRITE|PAGE_EXECUTE_WRITECOPY;
 if(!VirtualQuery(reinterpret_cast<const void*>(destination),&memory,sizeof(memory))||memory.State!=MEM_COMMIT||(memory.Protect&(PAGE_GUARD|PAGE_NOACCESS))||!(memory.Protect&executable)){SKSE::log::error("WRENCH_HIT_SCOPE non-executable predecessor; skipped");return false;}
 wrenchHitTrampoline.create(32);
 if(REL::Module::IsAE())previousWrenchHitAE=reinterpret_cast<WrenchHitAE>(wrenchHitTrampoline.write_call<5>(address,wrenchHitAE));
 else previousWrenchHitSE=reinterpret_cast<WrenchHitSE>(wrenchHitTrampoline.write_call<5>(address,wrenchHitSE));
 SKSE::log::info("WRENCH_HIT_SCOPE SE37633+16A/AE38586+FA runtimeAE={} predecessor={:X}",REL::Module::IsAE(),destination);return true;
}
