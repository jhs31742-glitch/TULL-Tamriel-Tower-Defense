#pragma once
#include <optional>
#include <string_view>
namespace tttd::panel {
struct OfferCommand {bool information;std::string_view id;};
inline std::optional<OfferCommand> parseOffer(std::string_view token){
 const bool info=token.starts_with("info:");
 if(!info&&!token.starts_with("buy:"))return {};
 const auto id=token.substr(info?5:4);
 if(id.empty()||id.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_")!=std::string_view::npos)return {};
 return OfferCommand{info,id};
}
inline std::string_view informationCue(unsigned rank,unsigned maximum){return rank>=maximum?"maximum":"requirements";}
}
