#pragma once
#include <optional>
#include <cmath>
#include <algorithm>
namespace tttd {
// Earliest capsule-sweep contact against a small spherical turret interaction volume.
template<class V>std::optional<float> sphereEntry(V from,V to,V center,float radius){
 auto d=to-from,m=from-center;
 auto dot=[](V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;};
 const float a=dot(d,d),c=dot(m,m)-radius*radius;
 if(!std::isfinite(a)||!std::isfinite(c)||!std::isfinite(radius)||radius<=0)return {};
 if(c<=0)return 0.f;if(a<1e-6f)return {};
 const float b=dot(m,d),disc=b*b-a*c;if(disc<0)return {};
 const float t=(-b-std::sqrt(disc))/a;return t>=0&&t<=1?std::optional(t):std::nullopt;
}
}
