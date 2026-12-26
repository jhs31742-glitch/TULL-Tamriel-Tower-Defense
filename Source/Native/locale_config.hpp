#pragma once
#include <optional>
#include <string_view>
namespace tttd::locale {
inline std::optional<unsigned> parseLine(std::string_view line){
 const auto comment=line.find_first_of(";#");line=line.substr(0,comment);
 auto trim=[](std::string_view s){const auto first=s.find_first_not_of(" \t\r\n");if(first==s.npos)return std::string_view{};return s.substr(first,s.find_last_not_of(" \t\r\n")-first+1);};
 line=trim(line);const auto equal=line.find('=');if(equal==line.npos||trim(line.substr(0,equal))!="language")return {};
 const auto value=trim(line.substr(equal+1));if(value=="en")return 1u;if(value=="ko")return 0u;return {};
}
}
