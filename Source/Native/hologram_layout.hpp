#pragma once
#include <array>
#include <algorithm>
#include <charconv>
#include <cmath>
#include <map>
#include <stdexcept>
#include <string>
#include <string_view>
#include <variant>
#include <vector>
namespace tttd::hologram {
// Bounded JSON reader for a visual-only authoring contract. No game authority.
struct Json {
 using Array=std::vector<Json>;using Object=std::map<std::string,Json>;
 std::variant<std::nullptr_t,bool,double,std::string,Array,Object> value;
 const Json& at(std::string_view key)const{const auto* o=std::get_if<Object>(&value);if(!o)throw std::runtime_error("object required");auto it=o->find(std::string(key));if(it==o->end())throw std::runtime_error("missing field: "+std::string(key));return it->second;}
 const Array& array()const{auto* a=std::get_if<Array>(&value);if(!a)throw std::runtime_error("array required");return *a;}
 std::string_view string()const{auto* s=std::get_if<std::string>(&value);if(!s)throw std::runtime_error("string required");return *s;}
 double number()const{auto* n=std::get_if<double>(&value);if(!n||!std::isfinite(*n))throw std::runtime_error("finite number required");return *n;}
};
class JsonReader {
 std::string_view text;std::size_t pos{},nodes{};
 [[noreturn]] void bad()const{throw std::runtime_error("invalid or oversized JSON");}
 void space(){while(pos<text.size()&&(text[pos]==' '||text[pos]=='\r'||text[pos]=='\n'||text[pos]=='\t'))++pos;}
 bool take(char c){space();if(pos<text.size()&&text[pos]==c){++pos;return true;}return false;}
 unsigned hex(){unsigned n=0;for(int i=0;i<4;++i){if(pos>=text.size())bad();char c=text[pos++];n<<=4;if(c>='0'&&c<='9')n+=c-'0';else if(c>='A'&&c<='F')n+=c-'A'+10;else if(c>='a'&&c<='f')n+=c-'a'+10;else bad();}return n;}
 static void utf8(std::string& s,unsigned c){if(c<0x80)s+=char(c);else if(c<0x800){s+=char(0xc0|(c>>6));s+=char(0x80|(c&63));}else if(c<0x10000){s+=char(0xe0|(c>>12));s+=char(0x80|((c>>6)&63));s+=char(0x80|(c&63));}else{s+=char(0xf0|(c>>18));s+=char(0x80|((c>>12)&63));s+=char(0x80|((c>>6)&63));s+=char(0x80|(c&63));}}
 std::string str(){if(!take('"'))bad();std::string result;while(pos<text.size()){unsigned char c=text[pos++];if(c=='"')return result;if(c<32)bad();if(c!='\\'){result+=char(c);continue;}if(pos>=text.size())bad();switch(text[pos++]){case '"':result+='"';break;case '\\':result+='\\';break;case '/':result+='/';break;case 'b':result+='\b';break;case 'f':result+='\f';break;case 'n':result+='\n';break;case 'r':result+='\r';break;case 't':result+='\t';break;case 'u':{unsigned n=hex();if(n>=0xd800&&n<=0xdbff){if(pos+2>text.size()||text[pos++]!='\\'||text[pos++]!='u')bad();auto low=hex();if(low<0xdc00||low>0xdfff)bad();n=0x10000+((n-0xd800)<<10)+(low-0xdc00);}else if(n>=0xdc00&&n<=0xdfff)bad();utf8(result,n);break;}default:bad();}}bad();}
 Json read(unsigned depth){space();if(depth>32||++nodes>65536||pos>=text.size())bad();char c=text[pos];
  if(c=='{'){++pos;Json::Object o;if(take('}'))return Json{o};do{auto key=str();if(!take(':'))bad();auto value=read(depth+1);if(!o.emplace(std::move(key),std::move(value)).second)bad();if(take('}'))return Json{o};}while(take(','));bad();}
  if(c=='['){++pos;Json::Array a;if(take(']'))return Json{a};do{a.push_back(read(depth+1));if(take(']'))return Json{a};}while(take(','));bad();}
  if(c=='"')return Json{str()};for(auto literal:{std::string_view("true"),std::string_view("false"),std::string_view("null")})if(text.substr(pos,literal.size())==literal){pos+=literal.size();if(literal=="null")return Json{nullptr};return Json{literal=="true"};}
  const auto start=pos;if(text[pos]=='-')++pos;if(pos>=text.size())bad();if(text[pos]=='0')++pos;else{if(text[pos]<'1'||text[pos]>'9')bad();while(pos<text.size()&&text[pos]>='0'&&text[pos]<='9')++pos;}
  if(pos<text.size()&&text[pos]=='.'){++pos;const auto n=pos;while(pos<text.size()&&text[pos]>='0'&&text[pos]<='9')++pos;if(pos==n)bad();}
  if(pos<text.size()&&(text[pos]=='e'||text[pos]=='E')){++pos;if(pos<text.size()&&(text[pos]=='+'||text[pos]=='-'))++pos;const auto n=pos;while(pos<text.size()&&text[pos]>='0'&&text[pos]<='9')++pos;if(pos==n)bad();}
  double n{};auto result=std::from_chars(text.data()+start,text.data()+pos,n);if(result.ec!=std::errc{}||result.ptr!=text.data()+pos||!std::isfinite(n))bad();return Json{n};
 }
public:
 explicit JsonReader(std::string_view input):text(input){if(text.size()>1024*1024)bad();if(text.starts_with("\xef\xbb\xbf"))pos=3;}
 Json parse(){auto result=read(0);space();if(pos!=text.size())bad();return result;}
};
using Vec=std::array<float,3>;using Basis=std::array<Vec,3>;
inline Vec add(Vec a,Vec b){return {a[0]+b[0],a[1]+b[1],a[2]+b[2]};}
inline Vec mul(Vec a,float s){return {a[0]*s,a[1]*s,a[2]*s};}
inline Vec cross(Vec a,Vec b){return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
inline Vec unit(Vec a){float n=std::hypot(a[0],a[1],a[2]);if(!std::isfinite(n)||n<1e-6f)throw std::runtime_error("zero normal");return mul(a,1/n);}
inline Vec yaw(Vec a,float radians){const float c=std::cos(radians),s=std::sin(radians);return {c*a[0]+s*a[1],-s*a[0]+c*a[1],a[2]};}
inline Basis basis(Vec normal,Vec angles){const auto n=unit(normal),x=unit(cross(n,std::abs(n[2])>.95f?Vec{1,0,0}:Vec{0,0,1})),z=unit(cross(x,n));Basis result;const float a=angles[0]*.0174532925199433f,b=angles[1]*.0174532925199433f,c=angles[2]*.0174532925199433f;
 for(unsigned i=0;i<3;++i){Vec v{};v[i]=1;float xx=v[0],yy=v[1]*std::cos(a)-v[2]*std::sin(a),zz=v[1]*std::sin(a)+v[2]*std::cos(a);float u=xx*std::cos(b)+zz*std::sin(b);zz=-xx*std::sin(b)+zz*std::cos(b);xx=u*std::cos(c)-yy*std::sin(c);yy=u*std::sin(c)+yy*std::cos(c);result[i]=add(add(mul(x,xx),mul(n,yy)),mul(z,zz));}return result;}
struct View {Vec position{},normal{0,1,0},rotation{},size{44,1,62};float scale{1};Basis axes{{{1,0,0},{0,1,0},{0,0,1}}};};
struct Layout {std::array<View,2> views;};
inline Layout defaults(){Layout l;l.views[0].position={-28,45,105};l.views[0].rotation={0,0,17};l.views[0].scale=.76f;l.views[1].position={-19,26,109};l.views[1].rotation={0,0,8};l.views[1].scale=.61f;for(auto& v:l.views)v.axes=basis(v.normal,v.rotation);return l;}
inline float scalar(const Json& j){const auto n=j.number();if(std::abs(n)>10000)throw std::runtime_error("value out of range");return float(n);}
inline Vec vec(const Json& j){const auto& a=j.array();if(a.size()!=3)throw std::runtime_error("three components required");return {scalar(a[0]),scalar(a[1]),scalar(a[2])};}
inline View readView(const Json& j){View v;v.position=vec(j.at("position"));v.normal=vec(j.at("normal"));v.rotation=vec(j.at("rotation"));v.size=vec(j.at("size"));v.scale=scalar(j.at("scale"));if(v.scale<.001f||v.scale>100||std::any_of(v.size.begin(),v.size.end(),[](float n){return n<=0;}))throw std::runtime_error("invalid dimensions");v.axes=basis(v.normal,v.rotation);return v;}
inline Layout parseLayout(std::string_view input){const auto root=JsonReader(input).parse();const auto schema=root.at("schema").string();Layout result;const std::array<std::string_view,2> keys{"firstPerson","thirdPerson"};
 if(schema=="TTTD_HOLOGRAM_LAYOUT_1"){
  if(root.at("origin").string()!="actorFeet"||root.at("units").string()!="Skyrim game units; Euler XYZ degrees"||root.at("rotationOrder").string()!="BaseNormalFrame * Rz * Ry * Rx")throw std::runtime_error("unsupported layout units or origin");
  const auto& ax=root.at("axes");if(ax.at("x").string()!="right"||ax.at("y").string()!="forward"||ax.at("z").string()!="up")throw std::runtime_error("unsupported coordinate axes");
  for(unsigned i=0;i<2;++i){const auto& j=root.at("views").at(keys[i]);auto v=readView(j);const auto& saved=j.at("basis").array();if(saved.size()!=3)throw std::runtime_error("basis required");for(unsigned c=0;c<3;++c){auto b=vec(saved[c]);for(unsigned r=0;r<3;++r)if(std::abs(b[r]-v.axes[c][r])>1e-4f)throw std::runtime_error("inconsistent rotation basis");}result.views[i]=v;}
 }else if(schema=="TULL_FORMATION_LIBRARY_1"){
  const Json* project=nullptr;for(const auto& spell:root.at("spells").array())if(spell.at("id").string()=="tttd-installation"){if(project)throw std::runtime_error("duplicate installation spell");project=&spell.at("project");}if(!project||project->at("schema").string()!="TULL_FORMATION_PROJECT_1")throw std::runtime_error("TTTD project required");
  const auto& anchor=project->at("anchors").at("actor");if(anchor.at("pivot").string()!="feet")throw std::runtime_error("actor feet origin required");const auto offset=yaw(vec(anchor.at("offset")),-scalar(anchor.at("yaw"))*.0174532925199433f);
  for(unsigned i=0;i<2;++i){const Json* panel=nullptr;for(const auto& asset:project->at("formations").at(keys[i]).at("assets").array())if(asset.at("group").string()=="TTTD_HOLOGRAM"){if(panel)throw std::runtime_error("duplicate panel");panel=&asset;}if(!panel||panel->at("anchor").string()!="actor"||panel->at("attachment").string()!="follow")throw std::runtime_error("actor-follow panel required");auto v=readView(*panel);v.position=add(v.position,offset);for(auto n:v.position)if(std::abs(n)>10000)throw std::runtime_error("offset out of range");result.views[i]=v;}
 }else throw std::runtime_error("unsupported layout schema");return result;
}
struct Pose {Vec position;Basis axes;float scale;};
inline Pose worldPose(const View& view,Vec feet,float actorYaw){Pose p{add(feet,yaw(view.position,actorYaw)),view.axes,view.scale};for(unsigned c=0;c<3;++c)p.axes[c]=mul(yaw(view.axes[c],actorYaw),view.size[c]);return p;}
}
