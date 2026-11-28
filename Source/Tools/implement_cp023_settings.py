from pathlib import Path
import shutil
r=Path('G:/SkyrimDev/TTTD'); e=r/'evidence/CP023_WHEEL_SETTINGS'; ui=r/'assets/Data/PrismaUI/views/TTTD'; native=r/'Source/Native'
for src,name in [(native,'NATIVE_BEFORE'),(ui,'UI_BEFORE')]:
    if not (e/name).exists():shutil.copytree(src,e/name)
def edit(path,old,new):
    s=path.read_text(encoding='utf-8-sig');assert old in s,(path,old[:90]);path.write_text(s.replace(old,new),encoding='utf-8')
p=native/'panel_settings.inl'
edit(p,'bool placementPreview{true};','bool wheelShade{true};bool placementPreview{true};')
edit(p,'std::filesystem::path panelSettingsPath;','''std::filesystem::path panelSettingsPath;
// Resolve the mapped DLL owner, not a virtual Data path which MO2 may redirect to Overwrite.
std::filesystem::path settingsOwnerPath(){
 static const int ownerAnchor{};HMODULE module{};
 if(!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS|GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,reinterpret_cast<LPCWSTR>(&ownerAnchor),&module))return {};
 using MappedName=DWORD(WINAPI*)(HANDLE,LPVOID,LPWSTR,DWORD);
 auto fn=reinterpret_cast<MappedName>(GetProcAddress(GetModuleHandleW(L"kernel32.dll"),"K32GetMappedFileNameW"));
 if(!fn)return {};std::wstring device(32768,L'\\0');auto n=fn(GetCurrentProcess(),module,device.data(),static_cast<DWORD>(device.size()));
 if(!n||n>=device.size())return {};device.resize(n);
 for(wchar_t drive=L'A';drive<=L'Z';++drive){wchar_t name[]{drive,L':',0};wchar_t prefix[32768]{};if(!QueryDosDeviceW(name,prefix,32768))continue;
  const std::wstring volume(prefix);if(device.size()>volume.size()&&device[volume.size()]==L'\\\\'&&CompareStringOrdinal(device.data(),static_cast<int>(volume.size()),volume.data(),static_cast<int>(volume.size()),TRUE)==CSTR_EQUAL){
   std::filesystem::path physical=std::wstring(name)+device.substr(volume.size());if(physical.filename()!=L"TTTDNative.dll")return {};return physical.parent_path()/L"TTTDSettings.ini";
  }
 }return {};
}''')
edit(p,'if(key=="wheelX"','if(key=="wheelShade"&&value<=1)panelSettings.wheelShade=bool(value);\n  if(key=="wheelX"')
edit(p,'auto temporary=panelSettingsPath;','if(panelSettingsPath.empty())return false;\n auto temporary=panelSettingsPath;')
edit(p,'out<<"wheelX="','out<<"wheelShade="<<unsigned(panelSettings.wheelShade)<<"\\n";out<<"wheelX="')
p=native/'plugin.cpp'
edit(p,'panelSettingsPath=path->parent_path()/"TTTDSettings.ini";loadPanelSettings();','''panelSettingsPath=settingsOwnerPath();
 if(panelSettingsPath.empty())SKSE::log::error("PANEL_SETTINGS owner resolution failed; file writes disabled");
 else{std::error_code ec;const bool present=std::filesystem::exists(panelSettingsPath,ec);
  if(present)loadPanelSettings();
  else if(!ec){auto owner=panelSettingsPath;panelSettingsPath=path->parent_path()/"TTTDSettings.ini";loadPanelSettings();panelSettingsPath=owner;if(!savePanelSettings())SKSE::log::error("PANEL_SETTINGS initial write failed");}
  SKSE::log::info("PANEL_SETTINGS file={}",panelSettingsPath.string());
 }''')
p=native/'selection_wheel.inl'
edit(p,'payload.pop_back();payload+=std::format(', 'payload.pop_back();payload+=std::format(",\\\"shade\\\":{}",panelSettings.wheelShade);payload+=std::format(')
edit(p,'unsigned values[3]{}','unsigned values[4]{}')
edit(p,'i<3;++i','i<4;++i')
edit(p,'(i<2&&split==rest.npos)||(i==2&&split!=rest.npos)','(i<3&&split==rest.npos)||(i==3&&split!=rest.npos)')
edit(p,'if(i<2)rest.remove_prefix','if(i<3)rest.remove_prefix')
edit(p,'values[2]>180)return;','values[2]>180||values[3]>1)return;')
edit(p,'panelSettings.wheelScale=values[2];','panelSettings.wheelScale=values[2];panelSettings.wheelShade=bool(values[3]);')
p=native/'progression_panel.inl'
edit(p,'통합 포탑 설치 주문 · 선택 휠 사용 가능','통합 포탑 설치 주문 지급 완료')
edit(p,'panelSettings.placementPreview);return out;','panelSettings.placementPreview);out.pop_back();out.pop_back();out+=std::format(",\\\"wheelShade\\\":{}}}}}",panelSettings.wheelShade);return out;')
edit(p,'else if(token=="settings:language:ko"','else if(token=="settings:wheelshade:0"||token=="settings:wheelshade:1"){panelSettings.wheelShade=token.ends_with(":1");valid=true;}\n  else if(token=="settings:wheelreset"){panelSettings.wheelX=5000;panelSettings.wheelY=5000;panelSettings.wheelScale=100;panelSettings.wheelShade=true;valid=true;}\n  else if(token=="settings:language:ko"')
p=ui/'wheel.html'
edit(p,'<div><button id="reset">初期化</button>','<div><button id="reset">初期化</button>') if False else None
edit(p,'<div><button id="reset">초기화</button>','<label><input id="shade-toggle" type="checkbox" checked> 게임 화면 어둡게 하기</label><div><button id="reset">기본값 복원</button>')
edit(p,'ESC · 변경 취소 후 작업대로 복귀','저장하면 모드 폴더에 적용 · ESC는 변경 취소')
p=ui/'wheel.js'
edit(p,'scale:100}', 'scale:100,shade:true}')
edit(p,"$('scale').value=layout.scale;","$('shade').hidden=layout.shade===false;$('shade-toggle').checked=layout.shade!==false;\n $('scale').value=layout.scale;")
edit(p,'scale:clamp(s.scale,40,180)}','scale:clamp(s.scale,40,180),shade:s.shade!==false}')
edit(p,"$('scale').addEventListener('input'", "$('shade-toggle').addEventListener('change',e=>{layout.shade=e.target.checked;fit();});\n$('scale').addEventListener('input'")
edit(p,'${layout.scale}`','${layout.scale}:${layout.shade?1:0}`')
p=ui/'panel.js'
edit(p,"row('포탑 선택 휠',wheelEdit,'드래그로 이동 · 크기 조절 · 기본 기능');", """row('포탑 선택 휠',wheelEdit,'드래그로 이동 · 크기 조절 · 모드 폴더에 저장');
  const wheelShade=elem('button','',options.wheelShade===false?'배경 어둡게 OFF':'배경 어둡게 ON');wheelShade.id='setting-wheel-shade';wheelShade.setAttribute('aria-pressed',String(options.wheelShade!==false));wheelShade.addEventListener('click',()=>command('settings:wheelshade:'+(options.wheelShade===false?'1':'0')));row('선택 휠 배경',wheelShade);
  const wheelReset=elem('button','','선택 휠 기본값 복원');wheelReset.id='setting-wheel-reset';wheelReset.addEventListener('click',()=>command('settings:wheelreset'));row('선택 휠 설정 복원',wheelReset,'위치·크기·배경을 복원합니다. 성장과 전투 설정은 유지됩니다.');""")
p=ui/'panel-i18n.js'
edit(p,"'통합 포탑 설치 주문 · 선택 휠 사용 가능':'Unified deployment spell granted / selection wheel available'", "'통합 포탑 설치 주문 지급 완료':'Unified deployment spell granted'")
edit(p,'const words={',"""const words={
'선택 휠 배경':'Selection wheel background','배경 어둡게 OFF':'Dim background OFF','배경 어둡게 ON':'Dim background ON','선택 휠 기본값 복원':'Restore wheel defaults','선택 휠 설정 복원':'Restore wheel settings','드래그로 이동 · 크기 조절 · 모드 폴더에 저장':'Drag and resize / saved in the mod folder','위치·크기·배경을 복원합니다. 성장과 전투 설정은 유지됩니다.':'Restores position, size and background. Keeps progression and combat settings.',""")
print('Settings source updated; range implementation untouched')
