#include "progression.hpp"
#include "ui_messages.hpp"
#include <iostream>
#include <fstream>
#include <format>
unsigned installationLanguage{};
std::string_view uiText(std::string_view s){return tttd::locale::text(s,installationLanguage!=0);}
#include "panel_text.inl"
bool korean(std::string_view s){for(unsigned char c:s)if(c>=0xEA&&c<=0xED)return true;return false;}
int main(int argc,char** argv){
 using namespace tttd::growth;
 std::string output="[";bool comma=false;unsigned count=0;
 for(unsigned lang:{0u,1u}){installationLanguage=lang;
  for(unsigned i=0;i<offerCount;++i)if(isOffer(i)){
   State state{};state.starter=state.toolClaimed=state.power=1;state.unlocked=15;state.earned=50;
   auto base=offer(state,i);
   for(unsigned rank=0;rank<=base.max;++rank){if(i<rankCount)state.ranks[i]=rank;else state.unlocked=rank?15:15&~(1u<<(i-unlockFirst+1));auto o=offer(state,i);auto parts=descriptionParts(o);auto label=jsonString(o.label);
    if(lang&&(korean(parts)||korean(label))){std::cerr<<"FAIL untranslated offer "<<i<<" rank "<<rank;return 1;}
    if(comma)output+=",";comma=true;output+=std::format("{{\"lang\":{},\"index\":{},\"rank\":{},\"label\":{},\"descriptionParts\":{}}}",lang,i,rank,label,parts);++count;
   }
  }
  for(const auto& row:tttd::locale::messages){const auto got=uiText(row.ko);if(lang&&korean(got)){std::cerr<<"FAIL catalog";return 2;}if(!lang&&got!=row.ko){std::cerr<<"FAIL Korean catalog";return 3;}}
  for(auto id:{steelSmithing,dwarvenSmithing,enchanter,arcaneBlacksmith,glassSmithing,ebonySmithing,extraEffect})if(tttd::locale::perk(id,lang!=0).empty())return 4;
 }
 output+="]";if(argc>1)std::ofstream(argv[1])<<output;
 installationLanguage=1;
 if(descriptionParts(offer(State{},Capacity)).find("\"1 tower\"")==std::string::npos)return 6;
 if(descriptionParts(offer(State{},MaintenanceStrength)).find("Tower Management increases damage by ")==std::string::npos)return 5;
 std::cout<<"PASS bilingual actual description/label payloads="<<count<<" all ranks, whole-message catalog, seven stable perk labels\n";
}
