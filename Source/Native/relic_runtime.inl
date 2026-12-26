// Optional CP127 relic component. All inventory/global mutations run on the game task queue.
namespace relic {
inline constexpr auto artifactLocalID=0x880;
std::atomic_bool acquired{false},bootComplete{false};
std::atomic<RE::FormID> artifactID{};
Clock::time_point nextSync{};
RE::FormID loggedStock{};
RE::TESObjectBOOK* artifact(){auto* d=RE::TESDataHandler::GetSingleton();return d?d->LookupForm<RE::TESObjectBOOK>(artifactLocalID,plugin):nullptr;}
bool enabled(){return artifactID.load()!=0;}
void resolve(){auto* b=artifact();artifactID=b?b->GetFormID():0;SKSE::log::info("RELIC_COMPONENT enabled={} artifact={:08X}",enabled(),artifactID.load());}
void reset(){acquired=false;bootComplete=false;nextSync={};loggedStock=0;}
void sync(bool force=false){
 if(!enabled())return;auto now=Clock::now();if(!force&&now<nextSync)return;nextSync=now+std::chrono::seconds(2);
 auto* p=RE::PlayerCharacter::GetSingleton();auto* d=RE::TESDataHandler::GetSingleton();auto* b=artifact();
 if(!p||!d||!b)return;
 auto* power=d->LookupForm<RE::SpellItem>(tttd::forms::panelPower,plugin);
 // The book teaches a dedicated description/attunement spell. Preserve its ordinary
 // learn-on-use behaviour, then hand it to the real power without replacing that power's description.
 auto* learned=d->LookupForm<RE::SpellItem>(0x88E,plugin);
 if(power&&learned&&p->HasSpell(learned)){
  if(!p->HasSpell(power))p->AddSpell(power);
  if(p->HasSpell(power)){p->RemoveSpell(learned);acquired=true;SKSE::log::info("RELIC_ATTUNED powerGranted=true teachingSpellRemoved=true");}
 }

 if(!acquired){if(power&&p->HasSpell(power))acquired=true;else{auto counts=p->GetInventoryCounts([b](RE::TESBoundObject& item){return &item==b;});auto entry=counts.find(b);if(entry!=counts.end()&&entry->second>0)acquired=true;}}
 auto* merchant=RE::TESForm::LookupByID<RE::Actor>(0x74340);
 auto* faction=merchant?merchant->GetVendorFaction():nullptr;
 auto* stock=faction?faction->vendorData.merchantContainer:nullptr;
 if(!stock)stock=RE::TESForm::LookupByID<RE::TESObjectREFR>(0x7434C);
 if(!stock)return;
 // Merchant restocking rebuilds the reference inventory from its base container.
 // A reference-only extra item can disappear during barter's initial restock,
 // then be re-added after the displayed list was built. Seed our one base entry
 // before that rebuild; never replace or clear any other merchant stock.
 auto* base=stock->GetBaseObject()?stock->GetBaseObject()->As<RE::TESObjectCONT>():nullptr;
 if(base){
  const auto oldBase=base->GetObjectCount(b);const int desired=acquired?0:1;
  if(oldBase<desired){const bool ok=base->AddObjectToContainer(b,desired-oldBase,nullptr);SKSE::log::info("RELIC_BASE_STOCK count={} desired={} added={} base={:08X}",oldBase,desired,ok,base->GetFormID());}
  else if(oldBase>desired){const bool ok=base->RemoveObjectFromContainer(b,oldBase-desired);SKSE::log::info("RELIC_BASE_STOCK count={} desired={} removed={} base={:08X}",oldBase,desired,ok,base->GetFormID());}
 }
 if(loggedStock!=stock->GetFormID()){
  loggedStock=stock->GetFormID();SKSE::log::info("RELIC_VENDOR stock={:08X} faction={:08X} acquired={} playerHasWorkshop={} keywordCount={}",loggedStock,faction?faction->GetFormID():0,acquired.load(),power&&p->HasSpell(power),b->numKeywords);
  for(std::uint32_t i=0;i<b->numKeywords;++i)if(auto* k=b->keywords[i])SKSE::log::info("RELIC_VENDOR_KEYWORD id={:08X} edid={}",k->GetFormID(),k->GetFormEditorID());
 }
 auto inventory=stock->GetInventoryCounts([b](RE::TESBoundObject& item){return &item==b;});auto found=inventory.find(b);int count=found==inventory.end()?0:found->second;
 // Only touch this one relic. Keep Ri'saad's gold and every other merchant item intact.
 if(acquired&&count>0){stock->RemoveItem(b,count,RE::ITEM_REMOVE_REASON::kRemove,nullptr,nullptr);SKSE::log::info("RELIC_STOCK remove={} acquired=1",count);}
 // Existing saves may already have a generated merchant inventory, predating the injected LVLI.
 if(!acquired&&count==0){stock->AddObjectToContainer(b,nullptr,1,nullptr);SKSE::log::info("RELIC_STOCK seed=1 acquired=0");}
 else if(!acquired&&count>1){stock->RemoveItem(b,count-1,RE::ITEM_REMOVE_REASON::kRemove,nullptr,nullptr);SKSE::log::info("RELIC_STOCK normalize={} -> 1",count);}
}
struct AcquisitionSink final:RE::BSTEventSink<RE::TESContainerChangedEvent>{
 RE::BSEventNotifyControl ProcessEvent(const RE::TESContainerChangedEvent* event,RE::BSTEventSource<RE::TESContainerChangedEvent>*)override{
  if(!event||!artifactID||event->baseObj!=artifactID||event->itemCount<=0||event->newContainer!=0x14)return RE::BSEventNotifyControl::kContinue;
  const auto generation=epoch.load();
  SKSE::GetTaskInterface()->AddTask([generation]{if(generation!=epoch||!ready)return;acquired=true;SKSE::log::info("RELIC_ACQUIRED latched=1 source=player_inventory");sync(true);});
  return RE::BSEventNotifyControl::kContinue;
 }
} acquisitionSink;
}
