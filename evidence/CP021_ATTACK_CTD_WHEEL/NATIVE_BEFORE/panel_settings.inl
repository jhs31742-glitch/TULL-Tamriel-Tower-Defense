// Startup before the worker, then main-thread access only. Never use UI JSON as game authority.
struct PanelSettings{unsigned wheelX{5000},wheelY{5000},wheelScale{100};unsigned language{},damagePercent{100},durabilityPercent{100};bool placementPreview{true};bool developer{bool(TTTD_DEVELOPER_FEATURES)};} panelSettings;
std::filesystem::path panelSettingsPath;
void loadPanelSettings(){
 std::ifstream input(panelSettingsPath);std::string line;
 while(std::getline(input,line)){const auto at=line.find('=');if(at==std::string::npos)continue;
  const auto key=line.substr(0,at);unsigned value{};const auto text=line.substr(at+1);auto parsed=std::from_chars(text.data(),text.data()+text.size(),value);
  if(parsed.ec!=std::errc{}||parsed.ptr!=text.data()+text.size())continue;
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
 auto temporary=panelSettingsPath;temporary+=L".tmp";
 {std::ofstream out(temporary,std::ios::trunc);out<<"wheelX="<<panelSettings.wheelX<<"\nwheelY="<<panelSettings.wheelY<<"\nwheelScale="<<panelSettings.wheelScale<<"\n";out<<"placementPreview="<<unsigned(panelSettings.placementPreview)<<"\n"<<"language="<<panelSettings.language<<"\ndamagePercent="<<panelSettings.damagePercent<<"\ndurabilityPercent="<<panelSettings.durabilityPercent<<"\ndeveloper="<<unsigned(panelSettings.developer)<<"\n";out.flush();if(!out.good())return false;}
 return MoveFileExW(temporary.c_str(),panelSettingsPath.c_str(),MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH)!=0;
}
