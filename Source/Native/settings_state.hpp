#pragma once
#include <array>
#include <algorithm>
#include <cstdint>
#include <optional>
namespace tttd::settings {
struct State {
 unsigned wheelX{8000},wheelY{5000},wheelScale{100};
 unsigned hudX{5000},hudY{9100},hudScale{100},hudOpacity{100},hudStyle{1};bool hudDisplay{true};
 unsigned language{},damagePercent{100},durabilityPercent{100},interfaceVolume{80};
 bool rangeDisplay{},wheelShade{false},placementPreview{true},hologramDisplay{true},developer{};
 unsigned abilityX{5000},abilityY{8300},abilityScale{100},abilityOpacity{100};bool abilityDisplay{true},abilityVertical{},hudVertical{};
};
inline State defaults(bool dev){State s;s.developer=dev;return s;}
using LegacyRecord=std::array<std::uint32_t,17>;
using Version2Record=std::array<std::uint32_t,22>;
using Version3Record=std::array<std::uint32_t,23>;
using Version4Record=std::array<std::uint32_t,24>;
using Record=std::array<std::uint32_t,25>;
inline Record encode(const State& s){return {s.wheelX,s.wheelY,s.wheelScale,s.hudX,s.hudY,s.hudScale,s.hudOpacity,s.hudStyle,unsigned(s.hudDisplay),s.language,s.damagePercent,s.durabilityPercent,unsigned(s.rangeDisplay),unsigned(s.wheelShade),unsigned(s.placementPreview),unsigned(s.hologramDisplay),unsigned(s.developer),s.abilityX,s.abilityY,s.abilityScale,unsigned(s.abilityDisplay),unsigned(s.abilityVertical),unsigned(s.hudVertical),s.abilityOpacity,s.interfaceVolume};}
inline std::optional<State> decode(const Record& r,bool allowDeveloper){
 if(r[0]>10000||r[1]>10000||r[2]<40||r[2]>180||r[3]>10000||r[4]>10000||r[5]<50||r[5]>200||r[6]<20||r[6]>100||r[7]>1||r[9]>1||r[10]<25||r[10]>500||r[11]<25||r[11]>500)return {};
 for(unsigned i:{8u,12u,13u,14u,15u,16u,20u,21u,22u})if(r[i]>1)return {};
 if(r[23]<20||r[23]>100||r[24]>100)return {};
 if(r[17]>10000||r[18]>10000||r[19]<50||r[19]>200)return {};
 State s;s.wheelX=r[0];s.wheelY=r[1];s.wheelScale=r[2];s.hudX=r[3];s.hudY=r[4];s.hudScale=r[5];s.hudOpacity=r[6];s.hudStyle=r[7];s.hudDisplay=r[8];s.language=r[9];s.damagePercent=r[10];s.durabilityPercent=r[11];s.rangeDisplay=r[12];s.wheelShade=r[13];s.placementPreview=r[14];s.hologramDisplay=r[15];s.developer=allowDeveloper&&r[16];s.abilityX=r[17];s.abilityY=r[18];s.abilityScale=r[19];s.abilityDisplay=r[20];s.abilityVertical=r[21];s.hudVertical=r[22];s.abilityOpacity=r[23];s.interfaceVolume=r[24];return s;
}
inline std::optional<State> decodeLegacy(const LegacyRecord& old,bool dev){auto r=encode(defaults(dev));std::copy(old.begin(),old.end(),r.begin());return decode(r,dev);}
inline bool valid(const State& s){return decode(encode(s),true).has_value();}
// No settings record (old/new game) always means the startup INI defaults, never the previous save.
inline State restore(const State& baseline,const std::optional<State>& saved,bool dev){State s=saved.value_or(baseline);s.developer=dev&&s.developer;return s;}
}
