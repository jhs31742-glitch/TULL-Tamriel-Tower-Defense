#pragma once
#include "placement_policy.hpp"
#include <string>
#include <cstdint>
namespace tttd::hud {
struct Context{bool playerReady{},menusVisible{},paused{},loading{},interactiveMenu{},ownUI{},cameraReady{};};
inline bool visible(const Context& c){return c.playerReady&&c.menusVisible&&!c.paused&&!c.loading&&!c.interactiveMenu&&!c.ownUI&&c.cameraReady;}
inline bool chargeVisible(bool contextVisible,unsigned unlocked,bool editor=false){return contextVisible&&(editor||(unlocked&1u)!=0);}
inline bool blocksMenu(std::string_view name,unsigned flags){return tttd::blocksWheel(name,flags);}
inline std::string packet(std::string_view markers,std::string_view charge,std::uint64_t generation,std::uint64_t sequence){return "{\"epoch\":"+std::to_string(generation)+",\"sequence\":"+std::to_string(sequence)+",\"markers\":"+std::string(markers)+",\"charge\":"+std::string(charge)+"}";}
inline bool acceptsDom(std::uint64_t expected,std::uint64_t completed){return completed&&(!expected||expected==completed);}
}
