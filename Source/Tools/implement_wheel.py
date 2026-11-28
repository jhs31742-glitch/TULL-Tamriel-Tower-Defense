from pathlib import Path
r=Path(r'G:\SkyrimDev\TTTD'); n=r/'Source/Native'; ui=r/'assets/Data/PrismaUI/views/TTTD'
def edit(p,a,b):
 s=p.read_text(encoding='utf-8'); assert a in s,(p,a[:90]); p.write_text(s.replace(a,b),encoding='utf-8')
edit(n/'plugin.cpp','void closePanel();','void closePanel();\nstd::atomic_bool wheelVisible{false};\nunsigned selectedKind{};\nvoid closeWheel(bool restorePanel=false);\nvoid resetSelection();\nvoid wheelContext();\nvoid openWheel(bool editor=false);')
edit(n/'plugin.cpp',' closePanel();\n ready=false;',' closeWheel();closePanel();\n ready=false;')
edit(n/'plugin.cpp','if(next!=epoch)return;for(auto& slot:slots)','if(next!=epoch)return;resetSelection();for(auto& slot:slots)')
edit(n/'plugin.cpp',' const bool paused=ui&&ui->GameIsPaused();',' wheelContext();\n const bool paused=ui&&ui->GameIsPaused();')
edit(n/'plugin.cpp','if(panelVisible&&down&&!held&&process==::GetCurrentProcessId())','if((panelVisible||wheelVisible)&&down&&!held&&process==::GetCurrentProcessId())')
edit(n/'plugin.cpp','if(generation!=epoch||!panelVisible)return;closePanel();','if(generation!=epoch)return;if(wheelVisible)closeWheel(true);else if(panelVisible)closePanel();')
edit(n/'plugin.cpp','#include "progression_panel.inl"','#include "progression_panel.inl"\n#include "selection_wheel.inl"')
edit(n/'placement_preview.inl','\"points\\\":{}}}', '\"points\\\":{},\\\"key\\\":\\\"{}\\\"}}')
edit(n/'placement_preview.inl','validPoint,points);','validPoint,points,std::array{\'W\',\'S\',\'A\',\'D\'}[selectedKind]);')
p=n/'progression_panel.inl'
start=p.read_text(encoding='utf-8').index(' auto* data=RE::TESDataHandler::GetSingleton();for(unsigned k=0;k<4;++k)if((s.unlocked')
s=p.read_text(encoding='utf-8'); end=s.index('\n}',start)
s=s[:start]+''' auto* data=RE::TESDataHandler::GetSingleton();
 for(unsigned k=0;k<4;++k)if(auto* spell=data->LookupForm<RE::SpellItem>(0x81C+k,plugin)){
  if(k==0&&((s.unlocked|debugMask.load())&1)){if(!player->HasSpell(spell))player->AddSpell(spell);}
  else if(player->HasSpell(spell))player->RemoveSpell(spell);
 }
 if(s.starter||s.toolClaimed||s.power||debugPower)if(auto* spell=data->LookupForm<RE::SpellItem>(tttd::forms::boostPower,plugin))player->AddSpell(spell);'''+s[end:]
start=s.index('  for(unsigned k=0;k<4;++k)',s.index('void syncProgressNative'));end=s.index('\n });',start)
s=s[:start]+'  grantUnlocked(player,state);'+s[end:]
s=s.replace(' if(token=="refresh"){',' if(token=="wheel:edit"){openWheel(true);return;}\n if(token=="refresh"){')
s=s.replace('void buffAllNative(RE::StaticFunctionTag*){','void performFleetMaintenance(){')
s=s.replace('void openPanelNative(RE::StaticFunctionTag*){','void openPanelNative(RE::StaticFunctionTag*){\n if(wheelVisible)return;')
# Basic starter must grant selection power too.
s=s.replace('if(toolRequest)grantUnlocked(player,currentGrowth());','grantUnlocked(player,currentGrowth());')
s=s.replace('4종 주문 시험 지급','단일 설치 주문 · 4종 선택 시험 해금').replace('4종 주문·스패너·전장 강화','단일 설치 주문·4종 선택·스패너·포탑 정비 능력')
p.write_text(s,encoding='utf-8')
edit(n/'panel_settings.inl','struct PanelSettings{unsigned language{},','struct PanelSettings{unsigned wheelX{5000},wheelY{5000},wheelScale{100};unsigned language{},')
edit(n/'panel_settings.inl','  if(key=="placementPreview"','  if(key=="wheelX"&&value<=10000)panelSettings.wheelX=value;\n  if(key=="wheelY"&&value<=10000)panelSettings.wheelY=value;\n  if(key=="wheelScale"&&value>=40&&value<=180)panelSettings.wheelScale=value;\n  if(key=="placementPreview"')
edit(n/'panel_settings.inl','out<<"placementPreview="','out<<"wheelX="<<panelSettings.wheelX<<"\\nwheelY="<<panelSettings.wheelY<<"\\nwheelScale="<<panelSettings.wheelScale<<"\\n";out<<"placementPreview="')
edit(ui/'index.html','}ctx.stroke();','}ctx.stroke();\n if(/^[WASD]$/.test(previewFrame.key||\'\')){ctx.font="bold 22px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillStyle=previewFrame.valid?"#79e5db":"#ed796b";ctx.fillText(previewFrame.key,cx,cy);}')
edit(ui/'panel.js',"  const previewToggle=", "  const wheelEdit=elem('button','','선택 휠 위치·크기 편집');wheelEdit.addEventListener('click',()=>command('wheel:edit'));row('포탑 선택 휠',wheelEdit,'드래그로 이동 · 크기 조절 · 기본 기능');\n  const previewToggle=")
for p in [n/'CMakeLists.txt',n/'plugin.cpp',n/'progression_panel.inl',ui/'panel.html',ui/'panel.js',ui/'panel-preview.js']:
 s=p.read_text(encoding='utf-8').replace('0.5.5-cp019','0.5.6-cp020').replace('0.5.5','0.5.6');p.write_text(s,encoding='utf-8')
