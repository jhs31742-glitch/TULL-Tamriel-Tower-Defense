#include "hud_load_gate.hpp"
#include "developer_policy.hpp"
#include "hud_policy.hpp"
#include "settings_state.hpp"
#include "wheel_layout.hpp"
#include "locale_config.hpp"
#include "wrench_resupply.hpp"
#include <iostream>
#include <fstream>
int main(int argc,char** argv){
 using namespace tttd::settings;auto baseline=defaults(true);State a=baseline,b=baseline;a.hudX=1000;a.hudOpacity=40;a.rangeDisplay=true;a.damagePercent=180;b.hudX=9000;b.hudOpacity=95;b.damagePercent=75;
 auto ar=decode(encode(a),true),br=decode(encode(b),true);if(!ar||!br||encode(*ar)!=encode(a)||encode(*br)!=encode(b))return 1;
 auto current=restore(baseline,ar,true);current=restore(baseline,br,true);if(current.hudX!=9000||current.damagePercent!=75)return 2;
 current=restore(baseline,{},true);if(encode(current)!=encode(baseline))return 3;current=restore(baseline,ar,false);if(current.developer||current.hudX!=1000)return 4;
 for(unsigned i=0;i<25;++i){auto bad=encode(a);bad[i]=99999;if(decode(bad,true))return 5;}
 auto v4=Version4Record{};auto saved=encode(a);std::copy_n(saved.begin(),24,v4.begin());auto restored=encode(defaults(true));std::copy(v4.begin(),v4.end(),restored.begin());auto migration=decode(restored,true);if(!migration||migration->interfaceVolume!=80||migration->hudX!=a.hudX)return 30;
 auto context=tttd::hud::Context{true,true,false,false,false,false,true};if(!tttd::hud::visible(context))return 6;
 for(unsigned i=0;i<7;++i){auto c=context;switch(i){case 0:c.playerReady=false;break;case 1:c.menusVisible=false;break;case 2:c.paused=true;break;case 3:c.loading=true;break;case 4:c.interactiveMenu=true;break;case 5:c.ownUI=true;break;case 6:c.cameraReady=false;break;}if(tttd::hud::visible(c))return 7;}
 for(auto name:{"Console","Loading Menu","Main Menu","InventoryMenu","MagicMenu","MapMenu","Dialogue Menu","Journal Menu"})if(!tttd::hud::blocksMenu(name,0))return 8;
 for(auto name:{"HUD Menu","PrismaUI_FocusMenu","HitMarker","BTPS Ovelay Menu","resistWidget","goldWidget"})if(tttd::hud::blocksMenu(name,0xFFFFFFFFu))return 9;
 if(!tttd::hud::blocksMenu("ThirdPartyUnpausedMenu",1u<<3)||tttd::hud::blocksMenu("PassiveOverlay",(1u<<8)|(1u<<10)))return 10;
 if(tttd::hud::acceptsDom(12,11)||!tttd::hud::acceptsDom(12,12)||!tttd::hud::acceptsDom(0,12)||tttd::hud::acceptsDom(0,0))return 11;
 for(auto name:{"Console","Loading Menu","Main Menu","InventoryMenu","MagicMenu","MapMenu","Dialogue Menu","Journal Menu","TweenMenu","FavoritesMenu"})if(!tttd::blocksPanel(name))return 12;
 for(auto name:{"PrismaUI_FocusMenu","HUD Menu","Cursor Menu","ThirdPartyCursorWidget","unregistered"})if(tttd::blocksPanel(name))return 13;
 if(!tttd::blocksWheel("ThirdPartyCursorWidget",1u<<2)||tttd::blocksPanel("ThirdPartyCursorWidget"))return 14;
 if(tttd::blocksWheel("BestiaryWidget",0x00018842)||tttd::hud::blocksMenu("BestiaryWidget",0x00018842))return 15;
 if(!defaults(true).abilityDisplay||defaults(true).rangeDisplay||defaults(true).hudX!=5000||defaults(true).hudY!=9100||defaults(true).abilityX!=5000||defaults(true).abilityY!=8300)return 16;
 auto custom=defaults(true);custom.abilityDisplay=false;custom.abilityVertical=true;custom.abilityX=1234;auto round=decode(encode(custom),true);if(!round||round->abilityDisplay||!round->abilityVertical||round->abilityX!=1234)return 17;
 LegacyRecord old{};auto full=encode(a);std::copy_n(full.begin(),17,old.begin());auto legacy=decodeLegacy(old,true);if(!legacy||!legacy->abilityDisplay||legacy->hudX!=a.hudX)return 18;
 if(tttd::locale::parseLine(" language = en ; installed ")!=1u||tttd::locale::parseLine("language=ko\r")!=0u||tttd::locale::parseLine("language=fr")||tttd::locale::parseLine("developer=en"))return 19;
 auto english=defaults(true);english.language=*tttd::locale::parseLine("language=en");if(restore(english,{},true).language!=1||restore(english,ar,true).language!=a.language)return 20;
 if(tttd::wrench::canResupply(false,5000)||tttd::wrench::canResupply(true,4999)||!tttd::wrench::canResupply(true,5000)||!tttd::wrench::canResupply(true,10000))return 21;
 auto opacity=defaults(true);opacity.abilityOpacity=47;auto op=decode(encode(opacity),true);if(!op||op->abilityOpacity!=47||defaults(true).wheelShade)return 22;
 Version3Record v3{};auto encoded=encode(opacity);std::copy_n(encoded.begin(),23,v3.begin());auto migrated=encode(defaults(true));std::copy(v3.begin(),v3.end(),migrated.begin());if(!decode(migrated,true)||decode(migrated,true)->abilityOpacity!=100)return 23;
 auto live=defaults(true);if(!applyWheelLayout(live,"live:7588:5211:119:0:5000:9100:100:70:1:1:5000:8300:100:1:1:1:45")||live.abilityOpacity!=45||!live.hudVertical||!live.abilityVertical)return 24;
 const auto unchanged=encode(live);for(auto bad:{"live:1:2", "live:7588:5211:119:0:5000:9100:100:70:1:1:5000:8300:100:1:1:1:10", "live:7588:5211:119:0:5000:9100:100:70:1:1:5000:8300:100:2:1:1:45", "live:7588:5211:119:0:5000:9100:100:70:1:1:5000:8300:100:1:1:1:45:", "live:7588:5211:119:0:5000:9100:100:70:1:1:5000:8300:100:1:1:1:45:99"})if(applyWheelLayout(live,bad)||encode(live)!=unchanged)return 25;
 if(!applyWheelLayout(live,"save:7588:5211:119:0:5000:9100:100:70:1:1:5000:8300:100:1:1:0")||live.abilityOpacity!=45||live.hudVertical)return 26;
 const auto fresh=defaults(false);if(fresh.rangeDisplay||!fresh.hologramDisplay||!fresh.placementPreview||!fresh.hudDisplay||!fresh.abilityDisplay)return 27;
 if(tttd::hud::chargeVisible(true,0)||tttd::hud::chargeVisible(true,8)||!tttd::hud::chargeVisible(true,1)||!tttd::hud::chargeVisible(true,15)||tttd::hud::chargeVisible(false,1)||!tttd::hud::chargeVisible(true,0,true))return 28;
 if(tttd::developer::available(false,true)||tttd::developer::available(true,false)||!tttd::developer::available(true,true)||tttd::developer::mayExecute(true,false,true)||tttd::developer::mayExecute(true,true,false)||!tttd::developer::mayExecute(true,true,true))return 29;
 tttd::hud::LoadGate gate;
 gate.sample(true,1);gate.sample(true,301);if(gate.blocked())return 40;
 auto previous=gate.revision.load();gate.loading(true);gate.sample(true,999);
 if(!gate.blocked()||previous==gate.revision.load())return 41;
 gate.loading(false);gate.sample(true,1100);gate.sample(false,1399);gate.sample(true,1500);
 gate.sample(true,1799);if(!gate.blocked())return 42;
 gate.sample(true,1800);if(gate.blocked())return 43;
 gate.invalidate();if(!gate.blocked())return 44;
 if(argc>1){std::ofstream out(argv[1]);out<<tttd::hud::packet("[]","{\"show\":false}",7,45);}
 std::cout<<"PASS save A/B isolation, old/new save fallback, fixed-width settings roundtrip/rejection and public DEV clamp; tm/paused/loading/interactive/own UI/camera HUD gates; overlay whitelist; stale DOM guard\n";
}
