#pragma once
#include "settings_state.hpp"
#include <charconv>
#include <string_view>
namespace tttd::settings {
// Exact field count and atomic validation: rejected UI input never partially changes a save.
inline bool applyWheelLayout(State& settings,std::string_view token){
 const bool live=token.starts_with("live:");if(!live&&!token.starts_with("save:"))return false;
 token.remove_prefix(5);std::array<unsigned,17> values{};unsigned count{};
 while(!token.empty()){
  if(count==values.size())return false;const auto at=token.find(':');const auto word=token.substr(0,at);
  const auto parsed=std::from_chars(word.data(),word.data()+word.size(),values[count]);
  if(parsed.ec!=std::errc{}||parsed.ptr!=word.data()+word.size())return false;++count;
  if(at==token.npos)break;token.remove_prefix(at+1);if(token.empty())return false;
 }
 // The previous native editor sent 16 values. Keep it working; new live updates require opacity.
 if(count!=17&&(live||count!=16))return false;
 auto candidate=settings;auto& v=values;
 if(v[3]>1||v[9]>1||v[13]>1||v[14]>1||v[15]>1)return false;
 candidate.wheelX=v[0];candidate.wheelY=v[1];candidate.wheelScale=v[2];candidate.wheelShade=v[3];
 candidate.hudX=v[4];candidate.hudY=v[5];candidate.hudScale=v[6];candidate.hudOpacity=v[7];candidate.hudStyle=v[8];candidate.hudDisplay=v[9];
 candidate.abilityX=v[10];candidate.abilityY=v[11];candidate.abilityScale=v[12];candidate.abilityDisplay=v[13];candidate.abilityVertical=v[14];candidate.hudVertical=v[15];
 if(count==17)candidate.abilityOpacity=v[16];if(!valid(candidate))return false;
 settings=candidate;return true;
}
}
