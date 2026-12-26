#pragma once
#include <array>
#include <cmath>
namespace tttd {
struct FormationPoint{float right{},forward{};};
inline std::array<FormationPoint,3> redeployFormation(unsigned count,float radius){
 if(count==1)return {{{0,radius},{},{}}};
 if(count==2)return {{{-radius,0},{radius,0},{}}};
 return {{{0,radius},{-.8660254f*radius,-.5f*radius},{.8660254f*radius,-.5f*radius}}};
}
}
