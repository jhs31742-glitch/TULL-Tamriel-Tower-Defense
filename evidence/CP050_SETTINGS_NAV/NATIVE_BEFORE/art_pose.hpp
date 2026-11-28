#pragma once
#include <RE/Skyrim.h>
#include <optional>
#include <cmath>
namespace tttd {
// Presentation only: local +Y follows flight; an authored -Y trail stays behind
// on ascent, at the apex and on descent. Reject invalid/zero engine velocity.
inline std::optional<RE::NiMatrix3> artFlightFrame(RE::NiPoint3 y){
 const float n=std::sqrt(y.x*y.x+y.y*y.y+y.z*y.z);if(!std::isfinite(n)||n<.001f)return {};y=y*(1.f/n);
 const float h=std::hypot(y.x,y.y),f=std::hypot(y.z,y.x);const RE::NiPoint3 x=h>.001f?RE::NiPoint3{y.y/h,-y.x/h,0}:RE::NiPoint3{y.z/f,0,-y.x/f};
 const RE::NiPoint3 z{x.y*y.z-x.z*y.y,x.z*y.x-x.x*y.z,x.x*y.y-x.y*y.x};RE::NiMatrix3 out;
 for(int r=0;r<3;++r){out.entry[r][0]=r==0?x.x:r==1?x.y:x.z;out.entry[r][1]=r==0?y.x:r==1?y.y:y.z;out.entry[r][2]=r==0?z.x:r==1?z.y:z.z;}return out;
}
// Arcana's world-to-parent conversion. A world point must never be assigned
// directly to an actor-attached local transform.
inline std::optional<RE::NiTransform> artLocalPose(const RE::NiTransform& parent,const RE::NiTransform& desired){
 if(!std::isfinite(parent.scale)||std::abs(parent.scale)<.001f||!std::isfinite(desired.scale)||desired.scale<=0)return {};
 const auto inverse=parent.rotate.Transpose();RE::NiTransform local;
 local.translate=inverse*(desired.translate-parent.translate)*(1.f/parent.scale);
 local.rotate=inverse*desired.rotate;local.scale=desired.scale/parent.scale;
 for(float v:{local.translate.x,local.translate.y,local.translate.z,local.scale})if(!std::isfinite(v))return {};
 for(int i=0;i<3;++i)for(int j=0;j<3;++j)if(!std::isfinite(local.rotate.entry[i][j]))return {};
 return local;
}
}
