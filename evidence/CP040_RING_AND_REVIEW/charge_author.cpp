#include "NifFile.hpp"
#include <filesystem>
#include <cmath>
#include <iostream>
#include <stdexcept>
using namespace nifly;
int wmain(int argc,wchar_t** argv){try{
 if(argc!=3)throw std::runtime_error("donor output");NifFile f;if(f.Load(std::filesystem::path(argv[1])))throw std::runtime_error("load");
 auto shapes=f.GetShapes();if(shapes.size()!=4)throw std::runtime_error("4 original shapes required");
 for(unsigned k=0;k<shapes.size();++k){auto* sh=shapes[k];auto old=*f.GetVertsForShape(sh);auto uv=*f.GetUvsForShape(sh);auto normals=*f.GetNormalsForShape(sh);std::vector<Vector3> verts;
  for(unsigned i=0;i<old.size();++i){auto v=old[i];float a=std::atan2(v.z,v.x),t=v.y/512.f,theta=-t*6.28318530718f;
   if(k==1||k==2){float radius=k==1?17.f:20.f,tube=k==1?.85f:.6f,y=k==1?-2.5f:2.5f;verts.emplace_back((radius+tube*std::cos(a))*std::cos(theta),y+tube*std::sin(a),(radius+tube*std::cos(a))*std::sin(theta));normals[i]=Vector3(std::cos(a)*std::cos(theta),std::sin(a),std::cos(a)*std::sin(theta));}
   else{float lat=(t-.5f)*3.12f,radius=k==0?8.5f:12.f;verts.emplace_back(radius*std::cos(lat)*std::cos(a),radius*std::sin(lat),radius*std::cos(lat)*std::sin(a));normals[i]=Vector3(std::cos(lat)*std::cos(a),std::sin(lat),std::cos(lat)*std::sin(a));}
   // Keep original UV, topology, flags, alpha, shader and controller graph.
  }
  f.SetVertsForShape(sh,verts);f.SetNormalsForShape(sh,normals);sh->UpdateBounds();
 }
 NifSaveOptions options;options.optimize=false;options.sortBlocks=false;if(f.Save(std::filesystem::path(argv[2]),options))throw std::runtime_error("save");
 std::cout<<"4_SHAPES_GEOMETRY_ONLY_COMPLETE\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
