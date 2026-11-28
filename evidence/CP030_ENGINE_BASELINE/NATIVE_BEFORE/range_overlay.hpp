#pragma once
#include <array>
#include <algorithm>
#include <cmath>
namespace tttd {
// Clip segments before sending them to the canvas, including circles crossing screen edges.
inline bool clipRangeLine(std::array<float,2>& a,std::array<float,2>& b){
 if(!std::isfinite(a[0])||!std::isfinite(a[1])||!std::isfinite(b[0])||!std::isfinite(b[1]))return false;
 const float dx=b[0]-a[0],dy=b[1]-a[1];float lo=0,hi=1;
 const std::array<float,4> p{-dx,dx,-dy,dy},q{a[0],1-a[0],a[1],1-a[1]};
 for(unsigned i=0;i<4;++i){if(p[i]==0){if(q[i]<0)return false;continue;}const float t=q[i]/p[i];if(p[i]<0)lo=std::max(lo,t);else hi=std::min(hi,t);if(lo>hi)return false;}
 b={a[0]+hi*dx,a[1]+hi*dy};a={a[0]+lo*dx,a[1]+lo*dy};return true;
}
}
