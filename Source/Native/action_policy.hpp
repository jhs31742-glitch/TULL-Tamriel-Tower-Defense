#pragma once
#include <algorithm>
#include <cmath>
#include <string_view>
namespace tttd::action {
inline bool explodes(std::string_view cause){return cause=="wheel_f"||cause=="destroyed"||cause=="wrench_power";}
inline float recovery(float current,float maximum,float fraction){if(!std::isfinite(current)||!std::isfinite(maximum)||!std::isfinite(fraction)||maximum<=0||current<=0)return 0;return std::clamp(maximum-current,0.f,maximum*std::clamp(fraction,0.f,1.f));}
}
