#pragma once
#include <cmath>
#include <algorithm>
namespace tttd {
inline constexpr float detonationRadius=280.f;
inline float detonationDamage(float attack,float maximumHP){
 if(!std::isfinite(attack)||!std::isfinite(maximumHP)||attack<0||maximumHP<0)return 0;
 return .5f*attack+.5f*maximumHP;
}
}
