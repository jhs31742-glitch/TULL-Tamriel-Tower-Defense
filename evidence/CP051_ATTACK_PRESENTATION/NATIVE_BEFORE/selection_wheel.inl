// Main-thread game state; Prisma view lifecycle is serialized on its UI task queue.
PrismaView wheelView{};
bool wheelDom{},wheelWanted{};std::atomic_bool wheelEditor{false};
std::atomic_bool wheelCreating{false};
Clock::time_point wheelOpened{},wheelFocusChecked{};
std::string wheelBlockReason(){
 auto* ui=RE::UI::GetSingleton();if(!ui)return "UI unavailable";if(!ui->IsShowingMenus())return "tm: menus hidden";
 for(const auto& menu:ui->menuStack){if(!menu)continue;std::string_view name="unregistered";
  for(const auto& entry:ui->menuMap)if(entry.second.menu.get()==menu.get()){name=entry.first.c_str();break;}
  const auto flags=menu->menuFlags.underlying();if(tttd::blocksWheel(name,flags))return std::format("{} flags={:08X}",name,flags);
 }return {};
}
bool wheelBlockedContext(){return !wheelBlockReason().empty();}
void resetSelection(){
 selectedKind=0;auto* data=RE::TESDataHandler::GetSingleton();
 if(auto* effect=data?data->LookupForm<RE::EffectSetting>(0x818,plugin):nullptr)effect->data.projectileBase=data->LookupForm<RE::BGSProjectile>(0x814,plugin);
 SKSE::log::info("WHEEL_RESET selected=0 session-only");
}
void closeWheel(bool restorePanel){
 const bool restore=restorePanel&&wheelEditor&&wheelVisible;wheelVisible=false;
 if(prisma)SKSE::GetTaskInterface()->AddUITask([restore]{wheelWanted=false;if(wheelView&&prisma->IsValid(wheelView)){prisma->Unfocus(wheelView);prisma->Hide(wheelView);}if(restore)openPanelNative(nullptr);});
}
void wheelContext(){
 if(!wheelVisible)return;
 auto* p=RE::PlayerCharacter::GetSingleton();
 const auto reason=wheelBlockReason();if(!p||p->IsDead()||!reason.empty()){SKSE::log::info("WHEEL_CONTEXT_CLOSE reason={}",reason);closeWheel();return;}
 const auto now=Clock::now();if(now-wheelOpened>std::chrono::seconds(1)&&now-wheelFocusChecked>std::chrono::milliseconds(250)&&prisma){
  wheelFocusChecked=now;const auto generation=epoch.load();
  SKSE::GetTaskInterface()->AddUITask([generation]{if(generation!=epoch||!wheelVisible||!prisma)return;if(wheelView&&!prisma->HasFocus(wheelView))SKSE::GetTaskInterface()->AddTask([generation]{if(generation==epoch&&wheelVisible)closeWheel();});});
 }
}
void sendWheelState(){
 auto s=currentGrowth();auto payload=std::format("{{\"editor\":{},\"x\":{},\"y\":{},\"scale\":{},\"selected\":{},\"unlocked\":{},\"cooldown\":{},\"armed\":{},\"language\":{}}}",wheelEditor.load(),panelSettings.wheelX,panelSettings.wheelY,panelSettings.wheelScale,selectedKind,s.unlocked|debugMask.load(),powerCooldown.load(),!(::GetAsyncKeyState('Z')&0x8000),panelSettings.language);
 payload.pop_back();payload+=std::format(",\"shade\":{}",panelSettings.wheelShade);payload+=std::format(",\"maintenance\":{}}}",bool(s.power||debugPower));
 auto e=epoch.load();SKSE::GetTaskInterface()->AddUITask([payload=std::move(payload),e]{if(e==epoch&&wheelVisible&&wheelDom)prisma->InteropCall(wheelView,"TTTDWheelUpdate",payload.c_str());});
}
void wheelCommand(std::string token){
 if(!ready||!wheelVisible||wheelBlockedContext()){closeWheel();return;}
 if(token=="close"){closeWheel(true);return;}
 if(wheelEditor){
  if(!token.starts_with("save:"))return;
  unsigned values[4]{};std::string_view rest(token);rest.remove_prefix(5);
  for(unsigned i=0;i<4;++i){auto split=rest.find(':');auto word=rest.substr(0,split);auto p=std::from_chars(word.data(),word.data()+word.size(),values[i]);if(p.ec!=std::errc{}||p.ptr!=word.data()+word.size()||(i<3&&split==rest.npos)||(i==3&&split!=rest.npos))return;if(i<3)rest.remove_prefix(split+1);}
  if(values[0]>10000||values[1]>10000||values[2]<40||values[2]>180||values[3]>1)return;
  auto before=panelSettings;panelSettings.wheelX=values[0];panelSettings.wheelY=values[1];panelSettings.wheelScale=values[2];panelSettings.wheelShade=bool(values[3]);
  if(!savePanelSettings()){panelSettings=before;SKSE::log::error("WHEEL_LAYOUT_SAVE failed");return;}closeWheel(true);return;
 }
 if(token=="z"){if(powerCooldown>0)return;closeWheel();performFleetMaintenance();return;}
 if(token.size()!=1||token[0]<'0'||token[0]>'3')return;
 const unsigned k=token[0]-'0';auto s=currentGrowth();if(!((s.unlocked|debugMask.load())&(1u<<k)))return;
 auto* data=RE::TESDataHandler::GetSingleton();auto* effect=data->LookupForm<RE::EffectSetting>(0x818,plugin);auto* projectile=data->LookupForm<RE::BGSProjectile>(0x814+k,plugin);if(!effect||!projectile)return;
 // Per-cast base is captured by the engine before impact. In-flight casts retain their kind.
 effect->data.projectileBase=projectile;selectedKind=k;SKSE::log::info("WHEEL_SELECT kind={} projectile={:08X}",k,projectile->GetFormID());closeWheel();
}
void wheelListener(const char* input){
 if(!input||!wheelVisible)return;const auto size=strnlen_s(input,65);if(!size||size>64)return;std::string token(input,size);
 if(token.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789:")!=std::string::npos)return;
 const auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([token=std::move(token),e]{if(e==epoch)wheelCommand(token);});
}
void openWheel(bool editor){
 const auto reason=wheelBlockReason();SKSE::log::info("WHEEL_REQUEST editor={} ready={} prisma={} visible={} blocked={}",editor,ready.load(),bool(prisma),wheelVisible.load(),reason);
 if(!ready||!prisma||wheelVisible||!reason.empty())return;
 auto s=currentGrowth();if(!editor&&!(s.starter||s.toolClaimed||s.power||debugPower||(debugMask.load()&1)))return;
 if(editor)closePanel();else if(panelVisible)return;
 wheelEditor=editor;wheelOpened=Clock::now();wheelFocusChecked=wheelOpened;const auto e=epoch.load();
 SKSE::GetTaskInterface()->AddUITask([e]{
  if(e!=epoch||!ready||!prisma)return;
  if(prisma->HasAnyActiveFocus()&&(!panelView||!prisma->HasFocus(panelView)))return;
  wheelWanted=true;
  auto activate=[](PrismaView v){
   if(!wheelWanted){prisma->Hide(v);return;}
   prisma->Show(v);prisma->SetOrder(v,100);wheelVisible=prisma->Focus(v,true,false);
   if(!wheelVisible){wheelWanted=false;prisma->Hide(v);SKSE::log::warn("WHEEL_FOCUS rejected");return;}SKSE::log::info("WHEEL_OPEN editor={} view={}",wheelEditor.load(),v);
   const auto generation=epoch.load();SKSE::GetTaskInterface()->AddTask([generation]{if(generation==epoch&&wheelVisible)sendWheelState();});
  };
  if(!wheelView){if(wheelCreating.exchange(true))return;
   wheelView=prisma->CreateView("TTTD/wheel.html",[](PrismaView v){wheelView=v;wheelDom=true;wheelCreating=false;if(!wheelWanted){prisma->Hide(v);return;}prisma->Show(v);prisma->SetOrder(v,100);wheelVisible=prisma->Focus(v,true,false);if(!wheelVisible){wheelWanted=false;prisma->Hide(v);SKSE::log::warn("WHEEL_FOCUS rejected");return;}SKSE::log::info("WHEEL_OPEN editor={} view={}",wheelEditor.load(),v);auto generation=epoch.load();SKSE::GetTaskInterface()->AddTask([generation]{if(generation==epoch&&wheelVisible)sendWheelState();});});
   if(!wheelView){wheelCreating=false;wheelWanted=false;return;}prisma->RegisterJSListener(wheelView,"tttdWheelCommand",wheelListener);
  }else if(wheelDom)activate(wheelView);
 });
}
void buffAllNative(RE::StaticFunctionTag*){const auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{if(e==epoch)openWheel(false);});}



