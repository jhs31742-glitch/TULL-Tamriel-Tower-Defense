#pragma once
#include <array>
#include <algorithm>
#include <cmath>
#include <optional>
namespace tttd {
inline bool inAttackRange(float x,float y,float z,float maximum,float minimum=0){
 if(!std::isfinite(x)||!std::isfinite(y)||!std::isfinite(z)||!std::isfinite(maximum)||!std::isfinite(minimum)||maximum<=0||minimum<0)return false;
 const double horizontal=double(x)*x+double(y)*y;
 return horizontal>=double(minimum)*minimum&&horizontal+double(z)*z<=double(maximum)*maximum;
}
inline std::optional<float> groundRangeRadius(float maximum,float height){
 if(!std::isfinite(maximum)||maximum<=0||!std::isfinite(height)||std::abs(height)>maximum)return {};
 return float(std::sqrt(std::max(0.,double(maximum)*maximum-double(height)*height)));
}
// Clip segments before sending them to the canvas, including circles crossing screen edges.
inline bool clipRangeLine(std::array<float,2>& a,std::array<float,2>& b){
 if(!std::isfinite(a[0])||!std::isfinite(a[1])||!std::isfinite(b[0])||!std::isfinite(b[1]))return false;
 const float dx=b[0]-a[0],dy=b[1]-a[1];float lo=0,hi=1;
 const std::array<float,4> p{-dx,dx,-dy,dy},q{a[0],1-a[0],a[1],1-a[1]};
 for(unsigned i=0;i<4;++i){if(p[i]==0){if(q[i]<0)return false;continue;}const float t=q[i]/p[i];if(p[i]<0)lo=std::max(lo,t);else hi=std::min(hi,t);if(lo>hi)return false;}
 b={a[0]+hi*dx,a[1]+hi*dy};a={a[0]+lo*dx,a[1]+lo*dy};return true;
}
}
