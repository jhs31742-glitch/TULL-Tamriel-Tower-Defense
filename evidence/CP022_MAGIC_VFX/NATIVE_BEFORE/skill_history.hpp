#pragma once
#include <algorithm>
#include <cmath>
namespace tttd {
struct SkillHistory {
 float smithing{},enchanting{};
 static bool validValue(float value){return std::isfinite(value)&&value>=0&&value<=10000;}
 bool valid()const{return validValue(smithing)&&validValue(enchanting);}
 bool observe(float smith,float enchant){if(!validValue(smith)||!validValue(enchant))return false;smithing=std::max(smithing,smith);enchanting=std::max(enchanting,enchant);return true;}
};
}
