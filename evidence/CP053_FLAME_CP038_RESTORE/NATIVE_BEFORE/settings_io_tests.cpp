#include <Windows.h>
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
 panelSettings.wheelX=3210;panelSettings.wheelY=6789;panelSettings.wheelScale=145;panelSettings.wheelShade=false;panelSettings.rangeDisplay=true;panelSettings.hologramDisplay=false;panelSettings.damagePercent=180;
 if(!savePanelSettings())return 1;panelSettings={};loadPanelSettings();
 if(panelSettings.wheelX!=3210||panelSettings.wheelY!=6789||panelSettings.wheelScale!=145||panelSettings.wheelShade||!panelSettings.rangeDisplay||panelSettings.damagePercent!=180||panelSettings.hologramDisplay)return 2;
 {std::ofstream out(panelSettingsPath);out<<"hologramDisplay=2\nwheelScale=999\nwheelX=-1\nwheelShade=2\nrangeDisplay=2\ndamagePercent=garbage\nwheelY=8123\n";}
 panelSettings={};loadPanelSettings();if(panelSettings.wheelScale!=100||panelSettings.wheelX!=5000||!panelSettings.wheelShade||panelSettings.rangeDisplay||panelSettings.damagePercent!=100||panelSettings.wheelY!=8123||!panelSettings.hologramDisplay)return 3;
 panelSettingsPath=folder/"missing"/"TTTDSettings.ini";if(savePanelSettings())return 4;
 panelSettingsPath.clear();if(savePanelSettings())return 5;
 std::filesystem::remove(folder/"TTTDSettings.ini");std::filesystem::remove(folder);
 std::cout<<"PASS settings roundtrip, bounds, malformed values and write failure guards; MO2 owner path runtime NOT_RUN\n";
}


