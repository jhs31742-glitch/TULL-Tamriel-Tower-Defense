#include "NifFile.hpp"
#include "tree_audit.hpp"
#include <filesystem>
#include <iostream>
#include <cmath>
#include <stdexcept>
using namespace nifly;
int wmain(int argc,wchar_t** argv){try{
 if(argc!=4)throw std::runtime_error("tower donor output");
 NifFile f,donor;if(f.Load(std::filesystem::path(argv[1]))||donor.Load(std::filesystem::path(argv[2])))throw std::runtime_error("load");
 auto originals=f.GetShapes();auto* prototype=donor.GetShapes().front();unsigned count=0;
 auto make=[&](const std::string& name,NiNode* parent,MatTransform pose,const std::vector<Vector3>& verts,const std::vector<Triangle>& tris,const std::vector<Vector2>& uv,const std::vector<Vector3>& normals,float gain){
  auto* group=f.AddNode(name,pose,parent);group->flags=15;group->transform.scale=.001f;
  auto* sh=f.CloneShape(prototype,name+"Geometry",&donor);if(!sh)throw std::runtime_error("clone");f.SetParentNode(sh,group);
  sh->transform=MatTransform{};sh->flags=14;f.SetVertsForShape(sh,verts);f.SetNormalsForShape(sh,normals);f.SetUvsForShape(sh,uv);sh->SetTriangles(tris);f.SetColorsForShape(sh,std::vector<Color4>(verts.size(),Color4(1,1,1,1)));sh->UpdateBounds();
  auto* material=dynamic_cast<BSEffectShaderProperty*>(f.GetShader(sh));if(!material)throw std::runtime_error("effect shader");material->sourceTexture=NiString(std::string("textures\\TTTD\\CP026\\White.dds"));material->baseColor=Color4(1,.47f,.035f,.85f);material->baseColorScale=gain;++count;
 };
 for(auto* old:originals){const auto name=old->name.get();bool conductor=name.find("Copper")!=std::string::npos||name.find("Rune")!=std::string::npos||name.find("Crystal")!=std::string::npos;bool trim=name.find("Gold")!=std::string::npos&&name.find("HoverBase")==std::string::npos;if(!conductor&&!trim)continue;
  auto verts=*f.GetVertsForShape(old);auto normals=*f.GetNormalsForShape(old);auto uv=*f.GetUvsForShape(old);for(size_t i=0;i<verts.size();++i){verts[i].x+=normals[i].x*.12f;verts[i].y+=normals[i].y*.12f;verts[i].z+=normals[i].z*.12f;}
  std::vector<Triangle> tris;old->GetTriangles(tris);make("HTBuffA"+std::to_string(count),f.GetParentNode(old),old->transform,verts,tris,uv,normals,conductor?2.1f:1.3f);
 }
 // The approved side contact and short conduction paths stay on the machine,
 // rather than emitting a column from the ground or the player's body.
 std::vector<Vector3> verts,normals;std::vector<Vector2> uv;std::vector<Triangle> tris;
 for(unsigned j=0;j<3;++j)for(unsigned k=0;k<12;++k){float t=k/12.f,u=(k+1)/12.f;auto point=[&](float a){return Vector3{40*(1-a)+(int(j)-1)*18*a,-13*(1-a)+(27+4*j)*a,50*(1-a)+(78-8*j)*a+10*std::sin(a*3.14159265f)};};auto a=point(t),b=point(u);unsigned v=unsigned(verts.size());for(auto p:{a,b})for(float side:{-1.f,1.f}){verts.push_back({p.x+side*.6f,p.y,p.z});normals.push_back({0,-1,0});uv.push_back({side<0?0.f:1.f,0});}tris.push_back(Triangle(v,v+1,v+2));tris.push_back(Triangle(v+1,v+3,v+2));}
 make("HTBuffAFlow",f.GetRootNode(),MatTransform{},verts,tris,uv,normals,4.f);
 verts.clear();normals.clear();uv.clear();tris.clear();for(unsigned k=0;k<8;++k){float a=k*3.14159265f/4;unsigned v=unsigned(verts.size());Vector3 p{40,-13,50};verts.push_back(p);verts.push_back({p.x+std::cos(a)*8,p.y,p.z+std::sin(a)*8});verts.push_back({p.x+std::cos(a+.2f)*3,p.y,p.z+std::sin(a+.2f)*3});for(int n=0;n<3;++n){normals.push_back({0,-1,0});uv.push_back({.5f,.5f});}tris.push_back(Triangle(v,v+1,v+2));}
 make("HTBuffAContact",f.GetRootNode(),MatTransform{},verts,tris,uv,normals,6.f);
 auditTree(f);f.FinalizeData();NifSaveOptions options;options.optimize=false;options.sortBlocks=false;if(f.Save(std::filesystem::path(argv[3]),options))throw std::runtime_error("save");NifFile check;if(check.Load(std::filesystem::path(argv[3]))||!check.IsValid()||check.GetShapes().size()!=originals.size()+count)throw std::runtime_error("readback");auditTree(check);std::cout<<"BUFF_A_AUTHORED original="<<originals.size()<<" added="<<count<<'\n';return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
