// Included inside the plugin namespace. Engine mutations run only in the main task queue.
PrismaView panelView{};
bool panelDom{},panelWanted{};
std::atomic_bool panelCreating{false};
std::string jsonString(std::string_view in){
 std::string out="\"";for(unsigned char c:in){if(c=='\"'||c=='\\'){out+='\\';out+=c;}else if(c=='\n')out+="\\n";else if(c>=32)out+=c;}return out+'\"';
}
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
std::string descriptionParts(const tttd::growth::Offer& o){
 std::string out="[";bool comma=false;auto text=[&](std::string_view t){if(comma)out+=",";comma=true;out+=jsonString(t);};
 auto num=[&](unsigned current,std::string unit,unsigned start,unsigned step,unsigned count){if(comma)out+=",";comma=true;out+="{\"value\":"+jsonString(std::to_string(current)+unit)+",\"rank\":"+std::to_string(o.rank)+",\"stages\":[";for(unsigned j=0;j<count;j++){if(j)out+=",";out+=jsonString(std::to_string(start+step*j)+unit);}out+="]}";};
 const unsigned r=o.rank;using namespace tttd::growth;
 if(o.index==Capacity){text("동시에 설치할 수 있는 포탑은 ");num(1+r,"기",2,1,2);text("입니다.");}
 else if(o.index==AllLife){text("모든 포탑의 기본 수명이 ");num(30+5*r,"초",35,5,4);text("입니다.");}
 else if(o.index==AllDurability){text("모든 포탑의 내구도를 ");num(50*r," HP",50,50,3);text(" 및 ");num(10*r,"%",10,10,3);text(" 강화합니다.");}
 else if(o.index==MaintenanceStrength){text("TTTD 포탑 관리으로 피해량을 ");num(30+10*r,"%",40,10,3);text(" 강화합니다.");}
 else if(o.index==MaintenanceTime){text("TTTD 포탑 관리의 강화 효과가 ");num(20+5*r,"초",25,5,3);text(" 지속됩니다.");}
 else if(o.index==Repair){text("정비 시 기본 회복량을 포함해 최대 내구도의 총 ");num(10+30*r,"%",40,30,3);text("를 회복합니다.");}
 else if(o.index<22){const auto f=(o.index-6)%4;if(f==0){text("기본 피해량을 ");num(10*r,"%",10,10,3);text(" 추가 강화합니다.");}else if(f==1){const unsigned step=o.kind==1?10:8;text(o.kind==1?"공격 시 도발 범위를 ":"사격 속도를 ");num(step*r,"%",step,step,3);text(" 늘립니다.");}else{text("사거리를 ");num(10*r,"%",10,10,3);text(" 늘립니다.");}}
 else text(o.description);return out+"]";
}
std::string panelSnapshot(std::string_view message={}){
 using namespace tttd::growth;
 auto* player=RE::PlayerCharacter::GetSingleton();auto skill=trackedSkills(player);if(!player||!skill)return {};
 auto s=currentGrowth();auto counts=materialCounts(player,materialForms());
 std::string out=std::format("{{\"version\":5,\"dev\":{},\"runtime\":{},\"playerLevel\":{},\"points\":{{\"earned\":{},\"spent\":{},\"available\":{}}},\"skills\":{{\"smithing\":{},\"enchanting\":{}}},\"starter\":{},\"capacity\":{},\"baseLifetime\":{},\"message\":{},\"materials\":[",
  bool(TTTD_DEVELOPER_FEATURES)&&panelSettings.developer,jsonString(REL::Module::get().version().string()),player->GetLevel(),s.earned,s.spent,available(s),skill->smithing,skill->enchanting,bool(s.starter),effectiveCapacity(s),30+5*s.ranks[AllLife],jsonString(message));
 for(unsigned i=0;i<5;++i){if(i)out+=",";out+=std::format("{{\"id\":{},\"name\":{},\"count\":{}}}",jsonString(materialKeys[i]),jsonString(materialNames[i]),counts[i]);}
 out+=std::format("],\"wrenchClaimed\":{},\"towers\":[",bool(s.toolClaimed));
 constexpr std::array<std::string_view,4> names{"연사형","방사형","장거리형","박격포형"};
 for(unsigned k=0;k<4;++k){auto p=tttd::growth::profile(s,static_cast<tttd::TurretKind>(k));if(k)out+=",";out+=std::format("{{\"name\":{},\"unlocked\":{},\"damage\":{},\"rate\":{},\"rangePct\":{},\"lifetime\":{},\"durability\":{},\"tauntRange\":{}}}",jsonString(names[k]),bool((s.unlocked|debugMask.load())&(1u<<k)),p.baseDamage*skill->multiplier*(panelSettings.damagePercent/100.f),p.shotsPerSecond,p.range/(tttd::profiles[0].range/100.f),lifetime(s,p.kind),durability(s,p.kind)*(panelSettings.durabilityPercent/100.f),tauntRange(s));}
 out+=std::format("],\"sharedDurability\":{{\"flat\":{},\"percent\":{}}},\"repairPercent\":{},\"buildVersion\":\"0.6.23-cp057\",\"upgrades\":[",durabilityFlat(s),durabilityPercent(s),100*repairFraction(s));
 bool offerComma=false;for(unsigned i=0;i<25;++i){if(!isOffer(i))continue;auto o=offer(s,i);if(offerComma)out+=",";offerComma=true;
  out+=std::format("{{\"id\":{},\"label\":{},\"description\":{},\"group\":{},\"kind\":{},\"rank\":{},\"max\":{},\"points\":{},\"canBuy\":{},\"reason\":{},\"requirements\":[",
   jsonString(o.id),jsonString(o.label),jsonString(o.description),jsonString(o.kind<0?(i==MaintenanceStrength||i==MaintenanceTime||i==Repair?"maintenance":"global"):"tower"),o.kind,o.rank,o.max,o.points,canBuy(s,o,skill->smithing,skill->enchanting,hasPerk(player,o.needs.perk),counts),jsonString(o.rank>=o.max?"최대 단계":"요구 조건·포인트·재료 확인"));
  bool comma=false;auto req=[&](std::string label,bool met){if(comma)out+=",";comma=true;out+=std::format("{{\"label\":{},\"met\":{}}}",jsonString(label),met);};
  if(!o.owned)req(o.kind<0?"스패너 · TTTD 포탑 관리 수령":"해당 포탑 설계 해금",false);
  if(o.needs.sum)req(std::format("제련 + 마법부여 합산 {:.0f} 이상",o.needs.sum),skill->smithing+skill->enchanting>=o.needs.sum);
  if(o.needs.smith)req(std::format("제련 {:.0f} 이상",o.needs.smith),skill->smithing>=o.needs.smith);
  if(o.needs.enchant)req(std::format("마법부여 {:.0f} 이상",o.needs.enchant),skill->enchanting>=o.needs.enchant);
  if(o.needs.perk)req(o.needs.perk==steelSmithing?"강철 제련 퍽":o.needs.perk==dwarvenSmithing?"드웨머 제련 퍽":"마법부여사 퍽",hasPerk(player,o.needs.perk));
  out+="],\"cost\":[";comma=false;
  for(unsigned m=0;m<5;++m)if(o.cost[m]){if(comma)out+=",";comma=true;out+=std::format("{{\"id\":{},\"name\":{},\"need\":{},\"have\":{}}}",jsonString(materialKeys[m]),jsonString(materialNames[m]),o.cost[m],counts[m]);}out+="],\"descriptionParts\":"+descriptionParts(o)+"}";
 }
 out+=std::format("],\"wrench\":{{\"amount\":{},\"duration\":{}}},\"power\":{{\"amount\":{},\"duration\":{},\"remaining\":{},\"unlocked\":{}}},\"active\":[",100*buffAmount(s,false),buffTime(s,false),100*buffAmount(s,true),buffTime(s,true),powerCooldown.load(),bool(s.power));
 bool comma=false;for(auto& slot:slots)if(slot.turret.get()&&slot.left>0){if(comma)out+=",";comma=true;out+=std::format("{{\"kind\":{},\"name\":{},\"remaining\":{},\"wrenchCooldown\":{},\"buffRemaining\":{},\"buffBonus\":{},\"health\":{},\"maxHealth\":{}}}",static_cast<unsigned>(slot.kind),jsonString(names[static_cast<unsigned>(slot.kind)]),slot.left,slot.buff.wrenchCD,slot.buff.left,slot.buff.amount*100,health(slot),slot.maxHealth);}out+=std::format("],\"settings\":{{\"language\":{},\"damagePercent\":{},\"durabilityPercent\":{},\"durabilitySupported\":true,\"developerAvailable\":{},\"developer\":{},\"placementPreview\":{}}}}}",jsonString(panelSettings.language?"en":"ko"),panelSettings.damagePercent,panelSettings.durabilityPercent,bool(TTTD_DEVELOPER_FEATURES),panelSettings.developer,panelSettings.placementPreview);out.pop_back();out.pop_back();out+=std::format(",\"wheelShade\":{},\"rangeDisplay\":{}}}}}",panelSettings.wheelShade,panelSettings.rangeDisplay);out.pop_back();out.pop_back();out+=std::format(",\"hologramDisplay\":{}}}}}",panelSettings.hologramDisplay);return out;
}
void updatePanel(std::string_view notice={}){
 auto payload=panelSnapshot(notice);auto e=epoch.load();
 if(payload.empty())return;
 SKSE::GetTaskInterface()->AddUITask([payload=std::move(payload),e]{if(e==epoch&&prisma&&panelView&&panelDom&&panelVisible)prisma->InteropCall(panelView,"TTTDPanelUpdate",payload.c_str());});
}
void closePanel(){
 panelVisible=false;
 if(!prisma)return;
 SKSE::GetTaskInterface()->AddUITask([]{panelWanted=false;if(panelView&&prisma->IsValid(panelView)){prisma->Unfocus(panelView);prisma->Hide(panelView);}});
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
void grantUnlocked(RE::PlayerCharacter* player,const tttd::growth::State& s){
 auto* data=RE::TESDataHandler::GetSingleton();
 for(unsigned k=0;k<4;++k)if(auto* spell=data->LookupForm<RE::SpellItem>(0x81C+k,plugin)){
  if(k==0&&((s.unlocked|debugMask.load())&1)){if(!player->HasSpell(spell))player->AddSpell(spell);}
  else if(player->HasSpell(spell))player->RemoveSpell(spell);
 }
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
 if(token=="close"){closePanel();return;}
 auto* player=RE::PlayerCharacter::GetSingleton();if(!player||player->IsDead()||!player->Get3D())return;
 if(token=="wheel:edit"){openWheel(true);return;}
 if(token=="refresh"){updatePanel();return;}
 if(token.starts_with("settings:")){
  auto before=panelSettings;bool valid=false;
  if(token=="settings:preview:0"||token=="settings:preview:1"){panelSettings.placementPreview=token.ends_with(":1");valid=true;}
  else if(token=="settings:hologram:0"||token=="settings:hologram:1"){panelSettings.hologramDisplay=token.ends_with(":1");valid=true;}
  else if(token=="settings:range:0"||token=="settings:range:1"){panelSettings.rangeDisplay=token.ends_with(":1");valid=true;}
  else if(token=="settings:wheelshade:0"||token=="settings:wheelshade:1"){panelSettings.wheelShade=token.ends_with(":1");valid=true;}
  else if(token=="settings:wheelreset"){panelSettings.wheelX=5000;panelSettings.wheelY=5000;panelSettings.wheelScale=100;panelSettings.wheelShade=true;valid=true;}
  else if(token=="settings:language:ko"||token=="settings:language:en"){panelSettings.language=token.ends_with(":en");valid=true;}
  else if(token=="settings:dev:0"||token=="settings:dev:1"){
   if(!TTTD_DEVELOPER_FEATURES){updatePanel("배포 빌드에서는 DEV 기능을 사용할 수 없습니다.");return;}
   panelSettings.developer=token.ends_with(":1");valid=true;
  }else if(token.starts_with("settings:damage:")){
   const auto value=std::string_view(token).substr(16);unsigned percent{};auto parsed=std::from_chars(value.data(),value.data()+value.size(),percent);
   if(parsed.ec==std::errc{}&&parsed.ptr==value.data()+value.size()&&percent>=25&&percent<=500){panelSettings.damagePercent=percent;valid=true;}
  }else if(token.starts_with("settings:durability:")){const auto v=std::string_view(token).substr(20);unsigned n{};auto p=std::from_chars(v.data(),v.data()+v.size(),n);if(p.ec==std::errc{}&&p.ptr==v.data()+v.size()&&n>=25&&n<=500){panelSettings.durabilityPercent=n;valid=true;}}
  if(!valid){updatePanel("설정 값 범위를 확인하십시오.");return;}
  if(!savePanelSettings()){panelSettings=before;updatePanel("설정 파일 저장 실패 · 이전 값을 유지합니다.");return;}
  SKSE::log::info("PANEL_SETTINGS language={} damagePercent={} developer={}",panelSettings.language,panelSettings.damagePercent,panelSettings.developer);updatePanel("설정을 저장했습니다.");return;
 }
 if(token.starts_with("debug:")){
#if TTTD_DEVELOPER_FEATURES
  if(!panelSettings.developer){updatePanel("설정에서 DEV 기능을 켜십시오.");return;}
  if(token=="debug:kit"){
   debugMask=15;debugCapacity=3;debugPower=true;grantUnlocked(player,currentGrowth());
   if(auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin)){auto inv=player->GetInventoryCounts();if(!inv.contains(tool)||inv[tool]<1)player->AddObjectToContainer(tool,nullptr,1,nullptr);}
   updatePanel("코어 시험: 단일 설치 주문·4종 선택·스패너·TTTD 포탑 관리·설치3기. 정식 해금/포인트는 유지되며 시험 권한은 로드 시 해제됩니다.");
  }
  else if(token=="debug:materials"){
   auto forms=materialForms();auto before=materialCounts(player,forms);
   if(std::any_of(forms.begin(),forms.end(),[](auto* form){return !form;})){
    SKSE::log::error("MATERIAL_GRANT rejected: unresolved material record");updatePanel("시험 재료 연결 실패 · 지급하지 않았습니다.");return;
   }
   for(unsigned i=0;i<5;i++)player->AddObjectToContainer(forms[i],nullptr,i==4?10000:100,nullptr);
   auto after=materialCounts(player,forms);unsigned verified=0;
   for(unsigned i=0;i<5;++i){const bool ok=after[i]==before[i]+(i==4?10000:100);verified+=ok;
    SKSE::log::info("MATERIAL_GRANT form={:08X} before={} after={} expected={} verified={}",forms[i]->GetFormID(),before[i],after[i],before[i]+(i==4?10000:100),ok);
   }
   updatePanel(verified==5?"주괴·강옥 100개, 골드 10000 지급 · 인벤토리 확인 완료":"시험 재료 지급 일부 확인 실패 · 개발 로그 확인 필요");
  }
  else if(token=="debug:spells"){debugMask=15;grantUnlocked(player,currentGrowth());updatePanel("단일 설치 주문 · 4종 선택 시험 해금 · 정식 해금과 포인트는 유지됩니다.");}
  else if(token=="debug:skills100"){auto* av=player->AsActorValueOwner();if(!av)return;if(!skillBackup)skillBackup=std::pair{av->GetBaseActorValue(RE::ActorValue::kSmithing),av->GetBaseActorValue(RE::ActorValue::kEnchanting)};av->SetBaseActorValue(RE::ActorValue::kSmithing,100);av->SetBaseActorValue(RE::ActorValue::kEnchanting,100);updatePanel("제련 · 마법부여 기본 숙련도 100 적용 · 퍽은 지급하지 않습니다.");}
  else if(token=="debug:skillsrestore"){auto* av=player->AsActorValueOwner();if(av&&skillBackup){av->SetBaseActorValue(RE::ActorValue::kSmithing,skillBackup->first);av->SetBaseActorValue(RE::ActorValue::kEnchanting,skillBackup->second);skillBackup.reset();updatePanel("이전 숙련도로 복원했습니다.");}}
  else if(token=="debug:recall"){for(auto& s:slots)retire(s);publish();updatePanel("설치 포탑 회수 완료");}
  else if(token=="debug:cooldowns"){powerCooldown=0;for(auto& s:slots)s.buff={};updatePanel("강화·쿨다운 초기화 완료");}
#else
  SKSE::log::warn("Rejected developer command in public build");
#endif
  return;
 }
 if(token=="claim:wrench"||token=="claim:rapid"){
  const bool toolRequest=token=="claim:wrench";auto state=currentGrowth();
  if((toolRequest&&state.toolClaimed)||(!toolRequest&&state.starter)){updatePanel("이미 1회 지급이 완료되었습니다.");return;}
  auto* data=RE::TESDataHandler::GetSingleton();
  if(toolRequest){auto* maintenance=data->LookupForm<RE::SpellItem>(tttd::forms::boostPower,plugin);if(!maintenance){updatePanel("TTTD 포탑 관리 레코드 확인 필요");return;}if(!player->HasSpell(maintenance))player->AddSpell(maintenance);if(!player->HasSpell(maintenance)){updatePanel("TTTD 포탑 관리 지급 확인 실패");return;}auto* tool=data->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);if(!tool){updatePanel("스패너 레코드 연결 확인 필요");return;}
   auto inv=player->GetInventoryCounts();if(!inv.contains(tool)||inv[tool]<1)player->AddObjectToContainer(tool,nullptr,1,nullptr);
   inv=player->GetInventoryCounts();if(!inv.contains(tool)||inv[tool]<1){updatePanel("스패너 지급 확인 실패 · 수령 상태 유지");return;}
  }else{auto* spell=data->LookupForm<RE::SpellItem>(0x81C,plugin);if(!spell){updatePanel("기본 주문 연결 확인 필요");return;}if(!player->HasSpell(spell))player->AddSpell(spell);if(!player->HasSpell(spell)){updatePanel("주문 지급 확인 실패 · 수령 상태 유지");return;}}
  {std::lock_guard lock(growthLock);tttd::growth::claim(growth,toolRequest);}grantUnlocked(player,currentGrowth());updatePanel(toolRequest?"스패너 · TTTD 포탑 관리 지급 완료":"통합 포탑 설치 주문 지급 완료");return;
 }
 if(!token.starts_with("buy:"))return;
 auto s=currentGrowth();auto skill=trackedSkills(player);if(!skill)return;
 for(unsigned i=0;i<25;++i){if(!tttd::growth::isOffer(i))continue;auto o=tttd::growth::offer(s,i);if(token.substr(4)!=o.id)continue;
  auto counts=materialCounts(player,materialForms());
  if(!tttd::growth::canBuy(s,o,skill->smithing,skill->enchanting,hasPerk(player,o.needs.perk),counts)){updatePanel("요구 조건·포인트·재료를 확인하십시오.");return;}
  // Ensure spell records exist before charging an unlock transaction.
  if(i>=22){auto id=0x81C+(i-21);if(!RE::TESDataHandler::GetSingleton()->LookupForm<RE::SpellItem>(id,plugin)){updatePanel("해금 주문 레코드 확인 필요");return;}}
  auto candidate=s;if(!tttd::growth::commit(candidate,i))return;
  if(!payMaterials(player,o)){updatePanel("재료 소비 실패 · 소비 재료 복구 처리");return;}
  {std::lock_guard lock(growthLock);growth=candidate;}grantUnlocked(player,candidate);updatePanel(o.label+" 투자 완료");return;
 }
}
void panelListener(const char* input){
 if(!input||!panelVisible)return;const auto size=strnlen_s(input,65);if(size==0||size>64)return;
 std::string token(input,size);if(token.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_:")!=std::string::npos)return;
 auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([token=std::move(token),e]{if(e==epoch)panelCommand(token);});
}
void openPanelNative(RE::StaticFunctionTag*){
 if(wheelVisible)return;
 auto e=epoch.load();SKSE::GetTaskInterface()->AddUITask([e]{
  if(e!=epoch||!ready||!prisma)return;
  if(prisma->HasAnyActiveFocus()&&(!panelView||!prisma->HasFocus(panelView)))return;
  panelWanted=true;
  if(!panelView){
   if(panelCreating.exchange(true))return;
   panelView=prisma->CreateView("TTTD/panel.html",[](PrismaView v){
    panelView=v;panelDom=true;panelCreating=false;
    if(!panelWanted){prisma->Hide(v);return;}
    prisma->Show(v);panelVisible=prisma->Focus(v,true,false);if(!panelVisible){panelWanted=false;prisma->Hide(v);return;}
    auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{if(e==epoch&&panelVisible)updatePanel();});
   });
   if(!panelView){panelCreating=false;return;}
   prisma->RegisterJSListener(panelView,"tttdCommand",panelListener);return;
  }
  if(panelDom){prisma->Show(panelView);panelVisible=prisma->Focus(panelView,true,false);if(!panelVisible){panelWanted=false;prisma->Hide(panelView);return;}SKSE::GetTaskInterface()->AddTask([e]{if(e==epoch&&panelVisible)updatePanel();});}
 });
}
void performFleetMaintenance(){
 auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{
  if(e!=epoch||!ready)return;
  if(powerCooldown>0){const auto text=std::format("TTTD: Maintenance cooldown {:.0f}s",std::ceil(powerCooldown.load()));RE::SendHUDMessage::ShowHUDMessage(text.c_str());return;}
  auto state=currentGrowth();if(!state.power&&!debugPower)return;
  bool any=false;for(auto& slot:slots)if(slot.turret.get()&&slot.left>0){slot.buff.apply(state,true);repairProxy(slot,state);slot.left=slot.total=tttd::growth::lifetime(state,slot.kind);any=true;}
  if(any){powerCooldown=60;publish();SKSE::log::info("FLEET_OVERDRIVE damageBonus={} duration={}",tttd::growth::buffAmount(state,true),tttd::growth::buffTime(state,true));RE::SendHUDMessage::ShowHUDMessage("TTTD: Tower maintenance complete");}
  else RE::SendHUDMessage::ShowHUDMessage("TTTD: No deployed towers");
 });
}









