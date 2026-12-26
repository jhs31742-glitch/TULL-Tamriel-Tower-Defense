// Shared verbatim by the plugin and exhaustive locale payload tests.
std::string jsonString(std::string_view in){
 in=uiText(in);std::string out="\"";for(unsigned char c:in){if(c=='\"'||c=='\\'){out+='\\';out+=c;}else if(c=='\n')out+="\\n";else if(c>=32)out+=c;}return out+'\"';
}
std::string descriptionParts(const tttd::growth::Offer& o){
 std::string out="[";bool comma=false;auto text=[&](std::string_view t){if(comma)out+=",";comma=true;out+=jsonString(t);};
 auto num=[&](unsigned current,std::string unit,unsigned start,int step,unsigned count){unit=uiText(unit);if(comma)out+=",";comma=true;out+="{\"value\":"+jsonString(std::to_string(current)+(installationLanguage&&o.index==tttd::growth::Capacity&&current==1?" tower":unit))+",\"rank\":"+std::to_string(o.rank)+",\"stages\":[";for(unsigned j=0;j<count;j++){if(j)out+=",";out+=jsonString(std::to_string(int(start)+step*int(j))+unit);}out+="]}";};
 const unsigned r=o.rank;using namespace tttd::growth;
 if(o.index==Capacity){text("동시에 설치할 수 있는 포탑은 ");num(1+r,"기",2,1,2);text("입니다.");}
 else if(o.index==AllLife){text("모든 포탑의 기본 수명이 ");num(30+5*r,"초",35,5,4);text("입니다.");}
 else if(o.index==AllDurability){text("모든 포탑의 내구도를 ");num(50*r," HP",50,50,3);text(" 및 ");num(10*r,"%",10,10,3);text(" 강화합니다.");}
 else if(o.index==MaintenanceStrength){text("포탑 관리로 피해량을 ");num(30+15*r,"%",45,15,2);text(" 강화합니다.");}
 else if(o.index==MaintenanceTime){text("포탑 관리의 강화 효과가 ");num(r==0?20:r==1?30:35,"초",30,5,2);text(" 지속됩니다.");}
 else if(o.index==Repair){text("정비 시 기본 회복량을 포함해 최대 내구도의 총 ");num(10+30*r,"%",40,30,3);text("를 회복합니다.");}
 else if(o.index>=22&&o.index<25){if(o.index==22){text("폭발 반경 증가: 강타·파괴 280, 전폭 ");num(static_cast<unsigned>(blastRadii[std::min<unsigned>(r,2)]),"",320,60,2);text("");}else if(o.index==23){text("재배치 성공 시 각 포탑의 최대 내구도의 ");num(10*r,"%",10,10,2);text("를 회복합니다. 수명과 정비 상태는 보존합니다.");}else{text("실제 회수 후 쿨타임은 ");num(20-2*r,"초",18,-2,2);text("입니다. 초과 충전은 지급하지 않습니다.");}}
 else if(o.index<22){const auto f=(o.index-6)%4;if(f==0){text("기본 피해량을 ");num(10*r,"%",10,10,3);text(" 추가 강화합니다.");}else if(f==1){const unsigned step=o.kind==1?10:8;text(o.kind==1?"공격 시 도발 범위를 ":"사격 속도를 ");num(step*r,"%",step,step,3);text(" 늘립니다.");}else{text("사거리를 ");num(15*r,"%",15,15,2);text(" 늘립니다.");}}
 else text(o.description);return out+"]";
}
