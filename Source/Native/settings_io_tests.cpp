#include <Windows.h>
#include "settings_state.hpp"
#include <filesystem>
#include <fstream>
#include <charconv>
#include <string>
#include <iostream>
#include <format>
#define TTTD_DEVELOPER_FEATURES 1
namespace { 
#include "panel_settings.inl"
}
int main(){
 const auto folder=std::filesystem::temp_directory_path()/std::format("TTTD-settings-test-{}",GetCurrentProcessId());
 std::filesystem::create_directories(folder);panelSettingsPath=folder/"TTTDSettings.ini";
 panelSettings.interfaceVolume=35;panelSettings.hudVertical=true;panelSettings.wheelX=3210;panelSettings.wheelY=6789;panelSettings.wheelScale=145;panelSettings.wheelShade=false;panelSettings.rangeDisplay=true;panelSettings.hologramDisplay=false;panelSettings.damagePercent=180;
 if(!saveDefaultPanelSettings())return 1;panelSettings={};loadPanelSettings();
 if(panelSettings.interfaceVolume!=35||!panelSettings.hudVertical||panelSettings.wheelX!=3210||panelSettings.wheelY!=6789||panelSettings.wheelScale!=145||panelSettings.wheelShade||!panelSettings.rangeDisplay||panelSettings.damagePercent!=180||panelSettings.hologramDisplay)return 2;
 {std::ofstream out(panelSettingsPath);out<<"interfaceVolume=101\nhologramDisplay=2\nwheelScale=999\nwheelX=-1\nwheelShade=2\nrangeDisplay=2\ndamagePercent=garbage\nwheelY=8123\n";}
 panelSettings={};loadPanelSettings();if(panelSettings.interfaceVolume!=80||panelSettings.wheelScale!=100||panelSettings.wheelX!=8000||panelSettings.wheelShade||panelSettings.rangeDisplay||panelSettings.damagePercent!=100||panelSettings.wheelY!=8123||!panelSettings.hologramDisplay)return 3;
 panelSettingsPath=folder/"missing"/"TTTDSettings.ini";if(saveDefaultPanelSettings())return 4;
 panelSettingsPath.clear();if(saveDefaultPanelSettings())return 5;
 std::filesystem::remove(folder/"TTTDSettings.ini");std::filesystem::remove(folder);
 auto old=tttd::settings::encode(tttd::settings::defaults(true));old[0]=1234;old[24]=80;auto decoded=tttd::settings::decode(old,true);if(!decoded||decoded->interfaceVolume!=80||decoded->wheelX!=1234)return 6;old[24]=101;if(tttd::settings::decode(old,true))return 7;
 std::cout<<"PASS settings roundtrip, bounds, malformed values and write failure guards; MO2 owner path runtime NOT_RUN\n";
}


