// Included inside the plugin namespace. Engine mutations run only in the main task queue.
PrismaView panelView{};
std::atomic_uint64_t panelSession{};
#include "ui_audio.inl"
bool panelDom{},panelWanted{};
std::atomic_bool panelCreating{false};
#include "panel_text.inl"
auto materialForms(){
 std::array<RE::TESBoundObject*,5> out{};auto* data=RE::TESDataHandler::GetSingleton();
 // LookupForm<T> tests T::FORMTYPE, not inheritance. TESBoundObject inherits None.
 for(unsigned i=0;i<5;++i)out[i]=data?data->LookupForm<RE::TESObjectMISC>(tttd::growth::materialIDs[i],"Skyrim.esm"):nullptr;return out;
}
auto materialCounts(RE::PlayerCharacter* player,const std::array<RE::TESBoundObject*,5>& forms){
 std::array<std::uint32_t,5> counts{};auto inv=player->GetInventoryCounts();
 for(unsigned i=0;i<5;++i)if(forms[i]){auto it=inv.find(forms[i]);if(it!=inv.end())counts[i]=std::max(0,it->second);}return counts;
}
bool hasPerk(RE::PlayerCharacter* player,std::uint32_t id){
 if(!id)return true;auto* perk=RE::TESDataHandler::GetSingleton()->LookupForm<RE::BGSPerk>(id,"Skyrim.esm");return perk&&player->HasPerk(perk);
}
std::string perkName(unsigned id){if(auto label=tttd::locale::perk(id,installationLanguage!=0);!label.empty())return std::string(label);auto* p=RE::TESDataHandler::GetSingleton()->LookupForm<RE::BGSPerk>(id,"Skyrim.esm");return p&&p->GetFullName()&&*p->GetFullName()?p->GetFullName():std::format("Perk {:06X}",id);}
bool requiredPerks(RE::PlayerCharacter* player,const tttd::growth::Requirements& r){return tttd::growth::meetsPerks(r,[&](unsigned id){return hasPerk(player,id);});}
std::string panelSnapshot(std::string_view message={}){
 using namespace tttd::growth;
 auto* player=RE::PlayerCharacter::GetSingleton();auto skill=trackedSkills(player);if(!player||!skill)return {};
 auto s=currentGrowth();auto counts=materialCounts(player,materialForms());
 std::string out=std::format("{{\"version\":6,\"epoch\":{},\"sequence\":{},\"dev\":{},\"runtime\":{},\"playerLevel\":{},\"points\":{{\"earned\":{},\"spent\":{},\"available\":{}}},\"skills\":{{\"smithing\":{},\"enchanting\":{}}},\"starter\":{},\"capacity\":{},\"baseLifetime\":{},\"message\":{},\"materials\":[",
  epoch.load(),++uiSequence,bool(TTTD_DEVELOPER_FEATURES)&&panelSettings.developer,jsonString(REL::Module::get().version().string()),player->GetLevel(),s.earned,s.spent,available(s),skill->smithing,skill->enchanting,bool(s.starter),effectiveCapacity(s),30+5*s.ranks[AllLife],jsonString(message));
 for(unsigned i=0;i<5;++i){if(i)out+=",";out+=std::format("{{\"id\":{},\"name\":{},\"count\":{}}}",jsonString(materialKeys[i]),jsonString(materialNames[i]),counts[i]);}
 out+=std::format("],\"wrenchClaimed\":{},\"towers\":[",bool(s.toolClaimed));
 constexpr std::array<std::string_view,4> names{"연사형","방사형","장거리형","박격포형"};
 for(unsigned k=0;k<4;++k){auto p=tttd::growth::profile(s,static_cast<tttd::TurretKind>(k));if(k)out+=",";out+=std::format("{{\"name\":{},\"unlocked\":{},\"damage\":{},\"rate\":{},\"rangePct\":{},\"lifetime\":{},\"durability\":{},\"tauntRange\":{}}}",jsonString(names[k]),bool((s.unlocked|debugMask.load())&(1u<<k)),p.baseDamage*skill->multiplier*(panelSettings.damagePercent/100.f),p.shotsPerSecond,p.range/(tttd::profiles[0].range/100.f),lifetime(s,p.kind),durability(s,p.kind)*(panelSettings.durabilityPercent/100.f),tauntRange(s));}
 out+=std::format("],\"sharedDurability\":{{\"flat\":{},\"percent\":{}}},\"repairPercent\":{},\"buildVersion\":\"1.0\",\"upgrades\":[",durabilityFlat(s),durabilityPercent(s),100*repairFraction(s));
 bool offerComma=false;for(unsigned i=0;i<tttd::growth::offerCount;++i){if(!isOffer(i))continue;auto o=offer(s,i);if(offerComma)out+=",";offerComma=true;
  out+=std::format("{{\"id\":{},\"label\":{},\"description\":{},\"group\":{},\"kind\":{},\"rank\":{},\"max\":{},\"points\":{},\"canBuy\":{},\"reason\":{},\"requirements\":[",
   jsonString(o.id),jsonString(o.label),jsonString(o.description),jsonString(i>=22&&i<25?"tactics":o.kind<0?(i==MaintenanceStrength||i==MaintenanceTime||i==Repair?"maintenance":"global"):"tower"),o.kind,o.rank,o.max,o.points,canBuy(s,o,skill->smithing,skill->enchanting,requiredPerks(player,o.needs),counts,player->GetLevel()),jsonString(o.rank>=o.max?"최대 단계":"요구 조건·포인트·재료 확인"));
  bool comma=false;auto req=[&](std::string label,bool met){if(comma)out+=",";comma=true;out+=std::format("{{\"label\":{},\"met\":{}}}",jsonString(label),met);};
  if(!o.owned)req(o.kind<0?"스패너 · 포탑 관리 수령":"해당 포탑 설계 해금",false);
  if(o.needs.sum)req(uiFormat("제련 + 마법부여 합산 {:.0f} 이상",o.needs.sum),skill->smithing+skill->enchanting>=o.needs.sum);
  if(o.needs.smith)req(uiFormat("제련 {:.0f} 이상",o.needs.smith),skill->smithing>=o.needs.smith);
  if(o.needs.enchant)req(uiFormat("마법부여 {:.0f} 이상",o.needs.enchant),skill->enchanting>=o.needs.enchant);
  if(o.needs.level)req(uiFormat("캐릭터 레벨 {} 이상",o.needs.level),player->GetLevel()>=o.needs.level);
  if(o.needs.perk)req(perkName(o.needs.perk)+(o.needs.alternative?(installationLanguage?" or ":" 또는 ")+perkName(o.needs.alternative):"")+(installationLanguage?" perk":" 퍽"),hasPerk(player,o.needs.perk)||(o.needs.alternative&&hasPerk(player,o.needs.alternative)));
  if(o.needs.perk2)req(perkName(o.needs.perk2)+(installationLanguage?" perk":" 퍽"),hasPerk(player,o.needs.perk2));
  out+="],\"cost\":[";comma=false;
  for(unsigned m=0;m<5;++m)if(o.cost[m]){if(comma)out+=",";comma=true;out+=std::format("{{\"id\":{},\"name\":{},\"need\":{},\"have\":{}}}",jsonString(materialKeys[m]),jsonString(materialNames[m]),o.cost[m],counts[m]);}out+="],\"descriptionParts\":"+descriptionParts(o)+"}";
 }
 out+=std::format("],\"tactics\":{{\"blastRadius\":{},\"redeployRepair\":{},\"recallCooldown\":{}}},\"wrench\":{{\"amount\":{},\"duration\":{}}},\"power\":{{\"amount\":{},\"duration\":{},\"remaining\":{},\"unlocked\":{}}},\"active\":[",blastRadius(s),100*redeployRepairFraction(s),recallCooldown(s),100*buffAmount(s,false),buffTime(s,false),100*buffAmount(s,true),buffTime(s,true),powerCooldown.load(),bool(s.power));
 bool comma=false;for(auto& slot:slots)if(slot.turret.get()&&slot.left>0){if(comma)out+=",";comma=true;out+=std::format("{{\"kind\":{},\"name\":{},\"remaining\":{},\"wrenchCooldown\":{},\"buffRemaining\":{},\"buffBonus\":{},\"health\":{},\"maxHealth\":{}}}",static_cast<unsigned>(slot.kind),jsonString(names[static_cast<unsigned>(slot.kind)]),slot.left,slot.buff.wrenchCD,slot.buff.left,slot.buff.amount*100,health(slot),slot.maxHealth);}out+=std::format("],\"settings\":{{\"language\":{},\"damagePercent\":{},\"durabilityPercent\":{},\"durabilitySupported\":true,\"developerAvailable\":{},\"developer\":{},\"placementPreview\":{}}}}}",jsonString(panelSettings.language?"en":"ko"),panelSettings.damagePercent,panelSettings.durabilityPercent,developerToolsAllowed,panelSettings.developer,panelSettings.placementPreview);out.pop_back();out.pop_back();out+=std::format(",\"wheelShade\":{},\"rangeDisplay\":{}}}}}",panelSettings.wheelShade,panelSettings.rangeDisplay);out.pop_back();out.pop_back();out+=std::format(",\"hologramDisplay\":{}}}}}",panelSettings.hologramDisplay);out.pop_back();out.pop_back();out+=std::format(",\"abilityDisplay\":{}}}}}",panelSettings.abilityDisplay);out.pop_back();out.pop_back();out+=std::format(",\"interfaceVolume\":{}}}}}",panelSettings.interfaceVolume);out.pop_back();out+=std::format(",\"build\":\"1.0\",\"panelSession\":{},\"relicBootRequired\":{}}}",panelSession.load(),relic::enabled()&&!relic::bootComplete.load());return out;
}
void updatePanel(std::string_view notice={},std::string_view audioCue={}){
 if(!audioCue.empty())uiAudio::enqueue(audioCue);
 auto payload=panelSnapshot(notice);auto e=epoch.load();
 if(payload.empty())return;
 payload.pop_back();payload+=std::format(",\"exMask\":{},\"exAccess\":{},\"exGold\":{}}}",ex::state.mask,(currentGrowth().spent>=50||ex::state.mask==ex::all),materialCounts(RE::PlayerCharacter::GetSingleton(),materialForms())[4]);
 if(ex::state.mask==ex::all){
  const auto& c=ex::cargo;
  payload.pop_back();payload+=std::format(",\"cargo\":{{\"route\":{},\"period\":{},\"elapsed\":{},\"ticks\":{},\"used\":{},\"capacity\":{},\"items\":[",c.route,tttd::expedition::periods[c.route],c.elapsed,c.ticks,c.used(),tttd::expedition::capacity);
  for(unsigned i=0;i<c.count.size();++i){
   if(i)payload+=",";
   payload+=std::format("[{},{}]",c.count[i],tttd::expedition::weight[i]);
  }
  payload+="]}}";
 }
 if(!audioCue.empty()){payload.pop_back();payload+=",\"audioCue\":"+jsonString(audioCue)+"}";}
 SKSE::GetTaskInterface()->AddUITask([payload=std::move(payload),e]{if(e==epoch&&prisma&&panelView&&panelDom&&panelVisible)prisma->InteropCall(panelView,"TTTDPanelUpdate",payload.c_str());});
}
void closePanel(std::string_view reason){
 const bool wasVisible=panelVisible.exchange(false);
 SKSE::log::info("PANEL_CLOSE reason={} wasVisible={}",reason,wasVisible);
 SKSE::GetTaskInterface()->AddTask([]{if(!panelVisible){uiAudio::stop();ex::silence(ex::score);}});
 if(!prisma)return;
 SKSE::GetTaskInterface()->AddUITask([]{panelWanted=false;if(panelView&&prisma->IsValid(panelView)){prisma->InteropCall(panelView,"TTTDAudioStop","");prisma->Unfocus(panelView);prisma->Hide(panelView);}});
}
bool payMaterials(RE::PlayerCharacter* player,const tttd::growth::Offer& o){
 auto forms=materialForms();auto before=materialCounts(player,forms);
 for(unsigned i=0;i<5;++i)if(o.cost[i]&&(!forms[i]||before[i]<o.cost[i]))return false;
 for(unsigned i=0;i<5;++i)if(o.cost[i])player->RemoveItem(forms[i],o.cost[i],RE::ITEM_REMOVE_REASON::kRemove,nullptr,nullptr);
 auto after=materialCounts(player,forms);bool success=true;
 for(unsigned i=0;i<5;++i)if(after[i]+o.cost[i]!=before[i])success=false;
 if(!success){for(unsigned i=0;i<5;++i)if(forms[i]&&after[i]<before[i])player->AddObjectToContainer(forms[i],nullptr,before[i]-after[i],nullptr);}
 return success;
}
void ensureEXWheel(RE::PlayerCharacter* player){
 if(!player||ex::state.mask!=ex::all)return;
 if(auto* data=RE::TESDataHandler::GetSingleton())
  if(auto* wheel=data->LookupForm<RE::SpellItem>(tttd::forms::boostPower,plugin);wheel&&!player->HasSpell(wheel))player->AddSpell(wheel);
}
void grantUnlocked(RE::PlayerCharacter* player,const tttd::growth::State& s){
 auto* data=RE::TESDataHandler::GetSingleton();
 if(auto* spell=data->LookupForm<RE::SpellItem>(0x81C,plugin)){
  if((s.unlocked|debugMask.load())&1){if(!player->HasSpell(spell))player->AddSpell(spell);}
  else if(player->HasSpell(spell))player->RemoveSpell(spell);
 }
 ensureEXWheel(player);
 if(s.starter||s.toolClaimed||s.power||debugPower||(debugMask.load()&1))if(auto* spell=data->LookupForm<RE::SpellItem>(tttd::forms::boostPower,plugin))player->AddSpell(spell);
}
void syncProgressNative(RE::StaticFunctionTag*){
 auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{
  if(e!=epoch||!ready)return;auto* player=RE::PlayerCharacter::GetSingleton();if(!player)return;
  auto state=currentGrowth();auto* data=RE::TESDataHandler::GetSingleton();
  grantUnlocked(player,state);
 });
}
void panelCommand(std::string token){
 SKSE::log::info("PANEL_COMMAND token={} visible={} ready={}",token,panelVisible.load(),ready.load());
 if(!panelVisible||!ready)return;
 if(token=="close"){closePanel("JS close command");return;}
 auto* player=RE::PlayerCharacter::GetSingleton();if(!player||player->IsDead()||!player->Get3D())return;
 if(token=="boot:complete"){if(relic::enabled()){relic::bootComplete=true;SKSE::log::info("RELIC_BOOT_COMPLETE saved=1");}updatePanel();return;}
 if(token=="boot:replay"){
#if TTTD_DEVELOPER_FEATURES
  if(tttd::developer::mayExecute(true,developerToolsAllowed,panelSettings.developer)){relic::bootComplete=false;updatePanel();}
#endif
  return;
 }
 if(relic::enabled()&&!relic::bootComplete&&token!="refresh"){SKSE::log::info("PANEL_COMMAND blocked=first_boot token={}",token);return;}
 if(token=="wheel:edit"){openWheel(true);return;}
 if(token=="ex:surface"||token=="ex:deep"||token=="ex:claim"){
  if(ex::state.mask!=ex::all){updatePanel();return;}
  if(token!="ex:claim"){ex::cargo.select(token=="ex:deep"?1u:0u);updatePanel({},"switch_f");return;}
  auto* data=RE::TESDataHandler::GetSingleton();
  if(!data){updatePanel();return;}
  auto received=ex::cargo.claim([&](unsigned id,unsigned count)->unsigned{
   RE::TESBoundObject* item=nullptr;
   if(id==0x3AD5B)item=data->LookupForm<RE::IngredientItem>(id,"Skyrim.esm");
   else if(id==0x2E4E4||id==0x2E4E6||id==0x2E4FC||id==0x2E500)item=data->LookupForm<RE::TESSoulGem>(id,"Skyrim.esm");
   else item=data->LookupForm<RE::TESObjectMISC>(id,"Skyrim.esm");
   if(!item)return 0;
   auto amount=[&](){auto inv=player->GetInventoryCounts([&](RE::TESBoundObject& o){return &o==item;});return inv.contains(item)?inv[item]:0;};
   int before=amount();player->AddObjectToContainer(item,nullptr,int(count),nullptr);
   return unsigned(std::max(0,amount()-before));
  });
  SKSE::log::info("EX_CLAIM received={} remain={}",received,ex::cargo.used());
  updatePanel({},received?"claim":"denied");return;
 }
 if(token=="ex:music"){if(ex::state.mask==ex::all)ex::startTrack(0x8B9,ex::score);return;}
 if(token=="ex:stop"){ex::silence(ex::score);return;}
 if(token.starts_with("ex:")){
  for(unsigned i=0;i<18;++i)if(token=="ex:"+std::to_string(i)){
   unsigned bit=1u<<i,cost=i==9?15000:5000;
   if(currentGrowth().spent<50||(ex::state.mask&bit)||(i==9&&ex::state.mask!=(ex::all^bit)))break;
   const auto forms=materialForms();auto before=materialCounts(player,forms)[4];if(!forms[4]||before<cost)break;
   player->RemoveItem(forms[4],cost,RE::ITEM_REMOVE_REASON::kRemove,nullptr,nullptr);
   auto after=materialCounts(player,forms)[4];
   if(before==after+cost){ex::state.mask|=bit;ex::cue(i==9?0x8B8:0x8B7);ensureEXWheel(player);}
   else if(after<before)player->AddObjectToContainer(forms[4],nullptr,before-after,nullptr);
   break;
  }updatePanel();return;
 }
 if(token=="refresh"){updatePanel();return;}
 if(token.starts_with("settings:")){
  auto before=panelSettings;bool valid=false;
  if(token.starts_with("settings:interface_volume:")){const auto v=std::string_view(token).substr(26);unsigned n{};auto p=std::from_chars(v.data(),v.data()+v.size(),n);if(p.ec==std::errc{}&&p.ptr==v.data()+v.size()&&n<=100){panelSettings.interfaceVolume=n;valid=true;}}
  else if(token=="settings:preview:0"||token=="settings:preview:1"){panelSettings.placementPreview=token.ends_with(":1");valid=true;}
  else if(token=="settings:hologram:0"||token=="settings:hologram:1"){panelSettings.hologramDisplay=token.ends_with(":1");valid=true;}
  else if(token=="settings:range:0"||token=="settings:range:1"){panelSettings.rangeDisplay=token.ends_with(":1");valid=true;}
  else if(token=="settings:wheelshade:0"||token=="settings:wheelshade:1"){panelSettings.wheelShade=token.ends_with(":1");valid=true;}
  else if(token=="settings:abilityhud:0"||token=="settings:abilityhud:1"){panelSettings.abilityDisplay=token.ends_with(":1");valid=true;}
  else if(token=="settings:wheelreset"){panelSettings.wheelX=8000;panelSettings.wheelY=5000;panelSettings.wheelScale=100;panelSettings.wheelShade=false;valid=true;}
  else if(token=="settings:language:ko"||token=="settings:language:en"){panelSettings.language=installationLanguage;valid=true;}
  else if(token=="settings:dev:0"||token=="settings:dev:1"){
   if(!tttd::developer::available(bool(TTTD_DEVELOPER_FEATURES),developerToolsAllowed)){updatePanel("이 배포본에서는 개발자 기능이 숨겨져 있습니다.");return;}
   panelSettings.developer=token.ends_with(":1");valid=true;
  }else if(token.starts_with("settings:damage:")){
   const auto value=std::string_view(token).substr(16);unsigned percent{};auto parsed=std::from_chars(value.data(),value.data()+value.size(),percent);
   if(parsed.ec==std::errc{}&&parsed.ptr==value.data()+value.size()&&percent>=25&&percent<=500){panelSettings.damagePercent=percent;valid=true;}
  }else if(token.starts_with("settings:durability:")){const auto v=std::string_view(token).substr(20);unsigned n{};auto p=std::from_chars(v.data(),v.data()+v.size(),n);if(p.ec==std::errc{}&&p.ptr==v.data()+v.size()&&n>=25&&n<=500){panelSettings.durabilityPercent=n;valid=true;}}
  if(!valid){updatePanel("설정 값 범위를 확인하십시오.");return;}
  if(!savePanelSettings()){panelSettings=before;updatePanel("설정 범위 확인 실패 · 이전 값을 유지합니다.");return;}
  SKSE::log::info("PANEL_SETTINGS language={} damagePercent={} developer={}",panelSettings.language,panelSettings.damagePercent,panelSettings.developer);updatePanel("현재 세이브에 설정 적용 · 게임 저장 시 함께 보존됩니다.");return;
 }
 if(token.starts_with("debug:")){
#if TTTD_DEVELOPER_FEATURES
  if(!tttd::developer::mayExecute(true,developerToolsAllowed,panelSettings.developer)){updatePanel("개발자 기능이 비활성화되어 있습니다.");return;}
  using namespace tttd::growth;
  if(token=="debug:ex30"||token=="debug:ex300"){
   const bool en=panelSettings.language;
   if(ex::state.mask!=ex::all){updatePanel(en?"Unlock EX first":"EX 해금이 필요합니다.");return;}
   auto n=ex::cargo.advance(token=="debug:ex30"?30.f:300.f);
   auto& c=ex::cargo;
   updatePanel(std::string(en?"Survey +":"탐사 +")+std::to_string(n)+(en?" ticks | ":"틱 | ")+std::to_string(unsigned(c.elapsed))+"/"+std::to_string(tttd::expedition::periods[c.route])+(en?" s | ":"초 | ")+std::to_string(c.used())+"/1000");
   return;
  }
  if(token=="debug:ex_reset"){
   if(ex::pending>0||ex::effect||ex::departing||ex::online){updatePanel(panelSettings.language?"Recall the ship first":"함선 귀환 후 초기화할 수 있습니다.");return;}
   ex::cooldown=0;updatePanel(panelSettings.language?"Ship cooldown reset":"함선 소환 쿨타임 초기화 완료");return;
  }
  if(token=="debug:ex_unlock"){ex::state.mask=ex::all;ensureEXWheel(player);updatePanel(panelSettings.language?"EX unlocked":"EX 즉시 해금 완료");return;}
  if(token=="debug:skills100"){auto* av=player->AsActorValueOwner();if(!av)return;av->SetBaseActorValue(RE::ActorValue::kSmithing,100);av->SetBaseActorValue(RE::ActorValue::kEnchanting,100);updatePanel("제련 100 · 마법부여 100 적용");return;}
  if(token=="debug:materials"){
   auto forms=materialForms();if(std::any_of(forms.begin(),forms.end(),[](auto* f){return !f;})){updatePanel("재료 연결 실패 · 지급 취소");return;}
   const std::array<unsigned,5> grant{200,200,200,200,50000};const auto before=materialCounts(player,forms);
   for(unsigned i=0;i<5;++i)player->AddObjectToContainer(forms[i],nullptr,grant[i],nullptr);
   const auto after=materialCounts(player,forms);bool ok=true;for(unsigned i=0;i<5;++i)ok&=after[i]==before[i]+grant[i];
   updatePanel(ok?"주괴·강옥 각 200개 · 골드 50000 고정 지급 완료":"재료 지급 일부 확인 실패 · 로그 확인 필요");return;
  }

  if(token=="debug:perks"){
   std::vector<RE::BGSPerk*> required;
   for(const auto& row:economyStages)for(unsigned id:{row.perk,row.perk2}){if(!id||hasPerk(player,id)||(id==row.perk&&row.alternative&&hasPerk(player,row.alternative)))continue;auto* p=RE::TESDataHandler::GetSingleton()->LookupForm<RE::BGSPerk>(id,"Skyrim.esm");if(!p){updatePanel("요구 퍽 레코드 확인 실패 · 지급 취소");return;}if(std::find(required.begin(),required.end(),p)==required.end())required.push_back(p);}
   for(auto* p:required)player->AddPerk(p);bool ok=true;for(const auto& row:economyStages){Requirements r{float(row.sum),float(row.smith),float(row.enchant),row.perk,row.level,row.perk2,row.alternative};ok&=requiredPerks(player,r);}
   updatePanel(ok?"전체 업그레이드의 요구 퍽 지급 완료 · 대체 제련 퍽은 한 경로만 지급":"요구 퍽 지급 확인 실패");return;
  }
  std::optional<Completion> scope;
  if(token=="debug:complete_all")scope=Completion::All;
  else if(token=="debug:unlock_all")scope=Completion::Unlocks;
  else if(token=="debug:complete_towers")scope=Completion::Towers;
  else if(token=="debug:complete_support")scope=Completion::Support;
  else if(token=="debug:complete_tactics")scope=Completion::Tactics;
  if(scope){auto candidate=complete(currentGrowth(),*scope);if(!valid(candidate)){updatePanel("DEV 완료 상태 검증 실패");return;}
   if(candidate.toolClaimed){auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);if(!tool){updatePanel("정비 공구 레코드 확인 실패");return;}auto inv=player->GetInventoryCounts();if(!inv.contains(tool)||inv[tool]<1)player->AddObjectToContainer(tool,nullptr,1,nullptr);}
   {std::lock_guard lock(growthLock);growth=candidate;}grantUnlocked(player,candidate);updatePanel("선택한 범위의 해금·업그레이드 완료 · 구매 재료 소모 없음");
  }
#else
  SKSE::log::warn("Rejected developer command in public build");
#endif
  return;
 }
 if(token=="resupply:wrench"){
  const auto state=currentGrowth();auto forms=materialForms();const auto before=materialCounts(player,forms);
  if(!tttd::wrench::canResupply(state.toolClaimed,before[4])){updatePanel(state.toolClaimed?"골드가 부족합니다. 재보급 비용: 5000골드":"먼저 무료 스패너를 수령하세요.");return;}
  auto* data=RE::TESDataHandler::GetSingleton();auto* tool=data?data->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin):nullptr;
  if(!tool||!forms[4]){updatePanel("스패너 재보급 레코드 확인 실패");return;}
  tttd::growth::Offer price{};price.cost[4]=tttd::wrench::resupplyCost;
  if(!payMaterials(player,price)){updatePanel("골드 지불 확인 실패 · 재보급 취소");return;}
  const auto oldInventory=player->GetInventoryCounts();const auto oldEntry=oldInventory.find(tool);const auto oldCount=oldEntry==oldInventory.end()?0:oldEntry->second;
  player->AddObjectToContainer(tool,nullptr,1,nullptr);
  const auto inventory=player->GetInventoryCounts();const auto entry=inventory.find(tool);const auto count=entry==inventory.end()?0:entry->second;
  if(count!=oldCount+1){player->AddObjectToContainer(forms[4],nullptr,tttd::wrench::resupplyCost,nullptr);SKSE::log::error("WRENCH_RESUPPLY grant verification failed old={} new={} refunded=5000",oldCount,count);updatePanel("스패너 지급 확인 실패 · 5000골드 환불");return;}
  SKSE::log::info("WRENCH_RESUPPLY cost=5000 before={} after={} goldBefore={} goldAfter={}",oldCount,count,before[4],materialCounts(player,forms)[4]);updatePanel("스패너 1개 재보급 완료 · 5000골드 지불","reissue");return;
 }
 if(token=="claim:wrench"||token=="claim:rapid"){
  const bool toolRequest=token=="claim:wrench";auto state=currentGrowth();
  if((toolRequest&&state.toolClaimed)||(!toolRequest&&state.starter)){updatePanel("이미 1회 지급이 완료되었습니다.");return;}
  auto* data=RE::TESDataHandler::GetSingleton();
  if(toolRequest){auto* maintenance=data->LookupForm<RE::SpellItem>(tttd::forms::boostPower,plugin);if(!maintenance){updatePanel("포탑 관리 레코드 확인 필요");return;}if(!player->HasSpell(maintenance))player->AddSpell(maintenance);if(!player->HasSpell(maintenance)){updatePanel("포탑 관리 지급 확인 실패");return;}auto* tool=data->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);if(!tool){updatePanel("스패너 레코드 연결 확인 필요");return;}
   auto inv=player->GetInventoryCounts();if(!inv.contains(tool)||inv[tool]<1)player->AddObjectToContainer(tool,nullptr,1,nullptr);
   inv=player->GetInventoryCounts();if(!inv.contains(tool)||inv[tool]<1){updatePanel("스패너 지급 확인 실패 · 수령 상태 유지");return;}
  }else{auto* spell=data->LookupForm<RE::SpellItem>(0x81C,plugin);if(!spell){updatePanel("기본 주문 연결 확인 필요");return;}if(!player->HasSpell(spell))player->AddSpell(spell);if(!player->HasSpell(spell)){updatePanel("주문 지급 확인 실패 · 수령 상태 유지");return;}}
  {std::lock_guard lock(growthLock);tttd::growth::claim(growth,toolRequest);}grantUnlocked(player,currentGrowth());updatePanel(toolRequest?"스패너 · 포탑 관리 지급 완료":"통합 포탑 설치 주문 지급 완료","claim");return;
 }
 const auto offerCommand=tttd::panel::parseOffer(token);if(!offerCommand)return;
 const bool information=offerCommand->information;
 auto s=currentGrowth();auto skill=trackedSkills(player);if(!skill)return;
 for(unsigned i=0;i<tttd::growth::offerCount;++i){if(!tttd::growth::isOffer(i))continue;auto o=tttd::growth::offer(s,i);if(offerCommand->id!=o.id)continue;
  if(information){updatePanel(o.rank>=o.max?(panelSettings.language?"Maximum upgrade level reached.":"최대 업그레이드 단계에 도달했습니다."):(panelSettings.language?"Upgrade requirements not met.":"업그레이드 요구 조건을 충족하지 못했습니다."),tttd::panel::informationCue(o.rank,o.max));return;}
  auto counts=materialCounts(player,materialForms());
  if(!tttd::growth::canBuy(s,o,skill->smithing,skill->enchanting,requiredPerks(player,o.needs),counts,player->GetLevel())){updatePanel("요구 조건·포인트·재료를 확인하십시오.",tttd::panel::informationCue(o.rank,o.max));return;}
  // All tower kinds use the single installation spell.
  if(i>=tttd::growth::unlockFirst&&!RE::TESDataHandler::GetSingleton()->LookupForm<RE::SpellItem>(0x81C,plugin)){updatePanel("통합 설치 주문 레코드 확인 필요");return;}
  auto candidate=s;if(!tttd::growth::commit(candidate,i))return;
  if(!payMaterials(player,o)){updatePanel("재료 소비 실패 · 소비 재료 복구 처리");return;}
  {std::lock_guard lock(growthLock);growth=candidate;}grantUnlocked(player,candidate);updatePanel(std::string(uiText(o.label))+std::string(uiText(" 투자 완료")),i>=tttd::growth::unlockFirst?"unlock":tttd::growth::offer(candidate,i).rank>=o.max?"maximum":"upgrade");return;
 }
}
void panelListener(const char* input){
 if(!input||!panelVisible)return;const auto size=strnlen_s(input,65);if(size==0||size>64)return;
 std::string token(input,size);if(token.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_:")!=std::string::npos)return;
 auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([token=std::move(token),e]{if(e==epoch)panelCommand(token);});
}
void openPanelNative(RE::StaticFunctionTag*){
 SKSE::log::info("PANEL_REQUEST ready={} visible={} wheel={}",ready.load(),panelVisible.load(),wheelVisible.load());
 if(wheelVisible)return;
 auto e=epoch.load();SKSE::GetTaskInterface()->AddUITask([e]{
  if(e!=epoch||!ready||!prisma||loadGate.blocked()){SKSE::log::info("PANEL_OPEN_REJECT staleOrUnavailable");return;}
  if(prisma->HasAnyActiveFocus()&&(!panelView||!prisma->HasFocus(panelView))){SKSE::log::info("PANEL_OPEN_REJECT another Prisma view owns focus");return;}
  panelWanted=true;++panelSession;
  if(!panelView){
   if(panelCreating.exchange(true))return;
   panelView=prisma->CreateView("TTTD/panel.html",[](PrismaView v){
    panelView=v;panelDom=true;panelCreating=false;
    if(!panelWanted||loadGate.blocked()){prisma->Hide(v);return;}
    prisma->Show(v);panelVisible=prisma->Focus(v,true,false);SKSE::log::info("PANEL_OPEN view={} focusQueued={}",v,panelVisible.load());if(!panelVisible){panelWanted=false;prisma->Hide(v);return;}
    auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{if(e==epoch&&panelVisible)updatePanel();});
   });
   if(!panelView){panelCreating=false;SKSE::log::warn("PANEL_OPEN_REJECT CreateView returned zero");return;}
   prisma->RegisterJSListener(panelView,"tttdCommand",panelListener);prisma->RegisterJSListener(panelView,"tttdAudio",uiAudio::listener);
   if(auto* v2=PRISMA_UI_API::RequestPluginAPI<PRISMA_UI_API::IVPrismaUI2>())v2->RegisterConsoleCallback(panelView,uiAudio::console);
   SKSE::log::info("UI_AUDIO_BRIDGE registered=true backend=SkyrimSoundDescriptors");return;
  }
  if(panelDom){prisma->Show(panelView);panelVisible=prisma->Focus(panelView,true,false);SKSE::log::info("PANEL_OPEN view={} focusQueued={}",panelView,panelVisible.load());if(!panelVisible){panelWanted=false;prisma->Hide(panelView);return;}SKSE::GetTaskInterface()->AddTask([e]{if(e==epoch&&panelVisible)updatePanel();});}
 });
}
void performFleetMaintenance(){
 auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{
  if(e!=epoch||!ready)return;
  if(powerCooldown>0){const auto text=uiFormat("TTTD: Maintenance cooldown {:.0f}s",std::ceil(powerCooldown.load()));RE::SendHUDMessage::ShowHUDMessage(text.c_str());return;}
  auto state=currentGrowth();if(!state.power&&!debugPower)return;
  bool any=false;for(auto& slot:slots)if(slot.turret.get()&&slot.left>0){slot.buff.apply(state,true);repairProxy(slot,state);slot.left=slot.total=tttd::growth::lifetime(state,slot.kind);any=true;}
  if(any){powerCooldown=60;publish();SKSE::log::info("FLEET_OVERDRIVE damageBonus={} duration={}",tttd::growth::buffAmount(state,true),tttd::growth::buffTime(state,true));RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: Tower maintenance complete").data());}
  else RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: No deployed towers").data());
 });
}












