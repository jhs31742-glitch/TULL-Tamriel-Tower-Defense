// Main-thread game state; Prisma view lifecycle is serialized on its UI task queue.
PrismaView wheelView{};
bool wheelDom{},wheelWanted{},wheelEditor{};
std::atomic_bool wheelCreating{false};
Clock::time_point wheelOpened{};
bool wheelBlockedContext(){
 auto* ui=RE::UI::GetSingleton();if(!ui||!ui->IsShowingMenus())return true;
 constexpr std::array<std::string_view,5> allowed{"HUD Menu","Cursor Menu","Fader Menu","Overlay Menu","PrismaUI_FocusMenu"};
 for(const auto& menu:ui->menuStack){if(!menu)continue;bool permitted=false;
  for(auto name:allowed)if(ui->GetMenu(name).get()==menu.get()){permitted=true;break;}
  if(!permitted)return true;
 }return false;
}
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
 if(!p||p->IsDead()||wheelBlockedContext()){closeWheel();return;}
 if(Clock::now()-wheelOpened>std::chrono::seconds(1)&&prisma&&wheelView&&!prisma->HasFocus(wheelView))closeWheel();
}
void sendWheelState(){
 auto s=currentGrowth();auto payload=std::format("{{\"editor\":{},\"x\":{},\"y\":{},\"scale\":{},\"selected\":{},\"unlocked\":{},\"cooldown\":{},\"armed\":{},\"language\":{}}}",wheelEditor,panelSettings.wheelX,panelSettings.wheelY,panelSettings.wheelScale,selectedKind,s.unlocked|debugMask.load(),powerCooldown.load(),!(::GetAsyncKeyState('Z')&0x8000),panelSettings.language);
 payload.pop_back();payload+=std::format(",\"maintenance\":{}}}",bool(s.power||debugPower));
 auto e=epoch.load();SKSE::GetTaskInterface()->AddUITask([payload=std::move(payload),e]{if(e==epoch&&wheelVisible&&wheelDom)prisma->InteropCall(wheelView,"TTTDWheelUpdate",payload.c_str());});
}
void wheelCommand(std::string token){
 if(!ready||!wheelVisible||wheelBlockedContext()){closeWheel();return;}
 if(token=="close"){closeWheel(true);return;}
 if(wheelEditor){
  if(!token.starts_with("save:"))return;
  unsigned values[3]{};std::string_view rest(token);rest.remove_prefix(5);
  for(unsigned i=0;i<3;++i){auto split=rest.find(':');auto word=rest.substr(0,split);auto p=std::from_chars(word.data(),word.data()+word.size(),values[i]);if(p.ec!=std::errc{}||p.ptr!=word.data()+word.size()||(i<2&&split==rest.npos)||(i==2&&split!=rest.npos))return;if(i<2)rest.remove_prefix(split+1);}
  if(values[0]>10000||values[1]>10000||values[2]<40||values[2]>180)return;
  auto before=panelSettings;panelSettings.wheelX=values[0];panelSettings.wheelY=values[1];panelSettings.wheelScale=values[2];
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
 if(!ready||!prisma||wheelVisible||wheelBlockedContext())return;
 auto s=currentGrowth();if(!editor&&!(s.starter||s.toolClaimed||s.power||debugPower||(debugMask.load()&1)))return;
 if(editor)closePanel();else if(panelVisible)return;
 wheelEditor=editor;wheelOpened=Clock::now();const auto e=epoch.load();
 SKSE::GetTaskInterface()->AddUITask([e]{
  if(e!=epoch||!ready||!prisma)return;
  if(prisma->HasAnyActiveFocus()&&(!panelView||!prisma->HasFocus(panelView)))return;
  wheelWanted=true;
  auto activate=[](PrismaView v){
   if(!wheelWanted){prisma->Hide(v);return;}
   prisma->Show(v);prisma->SetOrder(v,100);wheelVisible=prisma->Focus(v,true,false);
   if(!wheelVisible){wheelWanted=false;prisma->Hide(v);return;}
   const auto generation=epoch.load();SKSE::GetTaskInterface()->AddTask([generation]{if(generation==epoch&&wheelVisible)sendWheelState();});
  };
  if(!wheelView){if(wheelCreating.exchange(true))return;
   wheelView=prisma->CreateView("TTTD/wheel.html",[](PrismaView v){wheelView=v;wheelDom=true;wheelCreating=false;if(!wheelWanted){prisma->Hide(v);return;}prisma->Show(v);prisma->SetOrder(v,100);wheelVisible=prisma->Focus(v,true,false);if(!wheelVisible){wheelWanted=false;prisma->Hide(v);return;}auto generation=epoch.load();SKSE::GetTaskInterface()->AddTask([generation]{if(generation==epoch&&wheelVisible)sendWheelState();});});
   if(!wheelView){wheelCreating=false;wheelWanted=false;return;}prisma->RegisterJSListener(wheelView,"tttdWheelCommand",wheelListener);
  }else if(wheelDom)activate(wheelView);
 });
}
void buffAllNative(RE::StaticFunctionTag*){const auto e=epoch.load();SKSE::GetTaskInterface()->AddTask([e]{if(e==epoch)openWheel(false);});}



