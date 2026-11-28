// Startup before the worker, then main-thread access only. Never use UI JSON as game authority.
struct PanelSettings{unsigned wheelX{5000},wheelY{5000},wheelScale{100};unsigned language{},damagePercent{100},durabilityPercent{100};bool rangeDisplay{false};bool wheelShade{true};bool placementPreview{true};bool hologramDisplay{true};bool developer{bool(TTTD_DEVELOPER_FEATURES)};} panelSettings;
std::filesystem::path panelSettingsPath;
// Resolve the mapped DLL owner, not a virtual Data path which MO2 may redirect to Overwrite.
std::filesystem::path settingsOwnerPath(){
 static const int ownerAnchor{};HMODULE module{};
 if(!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS|GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,reinterpret_cast<LPCWSTR>(&ownerAnchor),&module))return {};
 using MappedName=DWORD(WINAPI*)(HANDLE,LPVOID,LPWSTR,DWORD);
 auto fn=reinterpret_cast<MappedName>(GetProcAddress(GetModuleHandleW(L"kernel32.dll"),"K32GetMappedFileNameW"));
 if(!fn)return {};std::wstring device(32768,L'\0');auto n=fn(GetCurrentProcess(),module,device.data(),static_cast<DWORD>(device.size()));
 if(!n||n>=device.size())return {};device.resize(n);
 for(wchar_t drive=L'A';drive<=L'Z';++drive){wchar_t name[]{drive,L':',0};wchar_t prefix[32768]{};if(!QueryDosDeviceW(name,prefix,32768))continue;
  const std::wstring volume(prefix);if(device.size()>volume.size()&&device[volume.size()]==L'\\'&&CompareStringOrdinal(device.data(),static_cast<int>(volume.size()),volume.data(),static_cast<int>(volume.size()),TRUE)==CSTR_EQUAL){
   std::filesystem::path physical=std::wstring(name)+device.substr(volume.size());if(physical.filename()!=L"TTTDNative.dll")return {};return physical.parent_path()/L"TTTDSettings.ini";
  }
 }return {};
}
void loadPanelSettings(){
 std::ifstream input(panelSettingsPath);std::string line;
 while(std::getline(input,line)){const auto at=line.find('=');if(at==std::string::npos)continue;
  const auto key=line.substr(0,at);unsigned value{};const auto text=line.substr(at+1);auto parsed=std::from_chars(text.data(),text.data()+text.size(),value);
  if(parsed.ec!=std::errc{}||parsed.ptr!=text.data()+text.size())continue;
  if(key=="hologramDisplay"&&value<=1)panelSettings.hologramDisplay=bool(value);
  if(key=="rangeDisplay"&&value<=1)panelSettings.rangeDisplay=bool(value);
  if(key=="wheelShade"&&value<=1)panelSettings.wheelShade=bool(value);
  if(key=="wheelX"&&value<=10000)panelSettings.wheelX=value;
  if(key=="wheelY"&&value<=10000)panelSettings.wheelY=value;
  if(key=="wheelScale"&&value>=40&&value<=180)panelSettings.wheelScale=value;
  if(key=="placementPreview"&&value<=1)panelSettings.placementPreview=bool(value);
  if(key=="language"&&value<=1)panelSettings.language=value;
  if(key=="damagePercent"&&value>=25&&value<=500)panelSettings.damagePercent=value;
  if(key=="durabilityPercent"&&value>=25&&value<=500)panelSettings.durabilityPercent=value;
  if(key=="developer"&&value<=1)panelSettings.developer=bool(TTTD_DEVELOPER_FEATURES)&&value;
 }
}
bool savePanelSettings(){
 if(panelSettingsPath.empty())return false;
 auto temporary=panelSettingsPath;temporary+=L".tmp";
 {std::ofstream out(temporary,std::ios::trunc);out<<"hologramDisplay="<<unsigned(panelSettings.hologramDisplay)<<"\n";out<<"rangeDisplay="<<unsigned(panelSettings.rangeDisplay)<<"\n";out<<"wheelShade="<<unsigned(panelSettings.wheelShade)<<"\n";out<<"wheelX="<<panelSettings.wheelX<<"\nwheelY="<<panelSettings.wheelY<<"\nwheelScale="<<panelSettings.wheelScale<<"\n";out<<"placementPreview="<<unsigned(panelSettings.placementPreview)<<"\n"<<"language="<<panelSettings.language<<"\ndamagePercent="<<panelSettings.damagePercent<<"\ndurabilityPercent="<<panelSettings.durabilityPercent<<"\ndeveloper="<<unsigned(panelSettings.developer)<<"\n";out.flush();if(!out.good())return false;}
 return MoveFileExW(temporary.c_str(),panelSettingsPath.c_str(),MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH)!=0;
}

