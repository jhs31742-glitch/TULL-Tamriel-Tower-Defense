#pragma once
#include <cmath>
namespace tttd {
struct RetirementClock {
 enum class Action {None,Disable,Delete};
 float age{};unsigned phase{};
 Action advance(float dt){
  if(phase>=2||!std::isfinite(dt)||dt<0)return Action::None;
  age+=dt;if(age<2.f)return Action::None;
  age=0;++phase;return phase==1?Action::Disable:Action::Delete;
 }
};
}
