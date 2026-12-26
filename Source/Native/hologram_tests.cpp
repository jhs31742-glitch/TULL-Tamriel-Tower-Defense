#include "hologram_layout.hpp"
#include "progression.hpp"
#include <fstream>
#include <iostream>
#include <iterator>
using namespace tttd::hologram;
bool near(float a,float b){return std::abs(a-b)<.001f;}
int main(int argc,char** argv){try{
 if(argc!=3&&argc!=4)return 1;auto load=[](const char* path){std::ifstream f(path,std::ios::binary);if(!f)throw std::runtime_error("fixture open failed");return std::string(std::istreambuf_iterator<char>(f),{});};auto source=load(argv[1]),normalized=load(argv[2]);auto a=parseLayout(source),b=parseLayout(normalized);
 if(argc==4){const auto approved=parseLayout(load(argv[3])),builtIn=defaults();for(unsigned i=0;i<2;++i){const auto& x=approved.views[i];const auto& y=builtIn.views[i];if(x.position!=y.position||x.rotation!=y.rotation||x.size!=y.size||!near(x.scale,y.scale))return 13;for(unsigned j=0;j<3;++j)for(unsigned k=0;k<3;++k)if(!near(x.axes[j][k],y.axes[j][k]))return 14;}std::cout<<"PASS CP049 approved layout matches compiled defaults\n";}
 if(a.views[0].position!=Vec{-28,45,105}||a.views[1].position!=Vec{-4,26,87})return 2;
 for(unsigned i=0;i<2;++i){if(a.views[i].position!=b.views[i].position||a.views[i].size!=Vec{44,1,62})return 3;for(float angle:{0.f,1.57079632679f,-.453785606f}){auto pose=worldPose(a.views[i],{100,200,30},angle);auto expected=add(Vec{100,200,30},yaw(a.views[i].position,angle));for(unsigned k=0;k<3;++k)if(!near(pose.position[k],expected[k]))return 4;for(unsigned k=0;k<3;++k)if(!near(std::hypot(pose.axes[k][0],pose.axes[k][1],pose.axes[k][2]),a.views[i].size[k]))return 5;}}
 if(!near(worldPose(a.views[1],{0,0,0},1.57079632679f).position[0],26)||!near(worldPose(a.views[1],{0,0,0},1.57079632679f).position[1],4))return 6;
 auto rejected=[](std::string s){try{parseLayout(s);return false;}catch(...){return true;}};for(auto bad:{std::string("{}"),std::string("{\"schema\":\"bad\"}"),std::string("{\"a\":1,\"a\":2}"),std::string("[01]"),std::string("1e999"),std::string("\"\\uD800\"")})if(!rejected(bad))return 7;
 auto changed=normalized;auto pos=changed.find("actorFeet");changed.replace(pos,9,"otherFeet");if(!rejected(changed))return 8;changed=normalized;pos=changed.find("degrees");changed.replace(pos,7,"radians");if(!rejected(changed))return 9;
 auto utf8=JsonReader("{\"name\":\"\\uD55C\\uAE00 \\ud83d\\ude00\"}").parse();if(utf8.at("name").string().empty())return 10;
 tttd::growth::State state{};for(unsigned rank=0;rank<=3;++rank){state.ranks[tttd::growth::Repair]=rank;if(!near(tttd::growth::repairFraction(state),std::array{.1f,.4f,.7f,1.f}[rank]))return 11;const float maxHP=260,current=250;const float repaired=std::min(maxHP-current,maxHP*tttd::growth::repairFraction(state));if(!near(current+repaired,maxHP))return 12;}
 std::cout<<"PASS user library + normalized layout agreement; preview yaw excluded; actor yaw/width/height preserved; malformed/duplicate/oversized units rejected; Unicode; maintenance 10/40/70/100 and max-HP cap\n";return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 99;}}
