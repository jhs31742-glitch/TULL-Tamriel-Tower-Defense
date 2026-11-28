#pragma once
#include <RE/Skyrim.h>
#include <optional>
#include <cmath>
namespace tttd {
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
