#pragma once
#include <cstdint>
#include <unordered_set>
namespace tttd {
inline bool blockFriendlyImpact(bool ownProjectile,bool actor,std::uint32_t target,const std::unordered_set<std::uint32_t>* hostile,bool turretProxy=false){
 return ownProjectile&&actor&&(turretProxy||!hostile||!hostile->contains(target));
}
}
