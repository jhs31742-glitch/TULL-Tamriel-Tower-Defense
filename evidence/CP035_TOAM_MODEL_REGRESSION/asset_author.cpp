#include "NifFile.hpp"
#include <filesystem>
#include <iostream>
#include <map>
#include <stdexcept>
using namespace nifly;
// Follow TOAM's native CloneShape author: keep its real BSFadeNode/header and
// clone real shader/alpha children. Never call CreateShapeFromData or New().
int wmain(int argc,wchar_t** argv){try{
 if(argc<4)throw std::runtime_error("donor output input [warm-charge-input]");
 NifFile f;if(f.Load(std::filesystem::path(argv[1])))throw std::runtime_error("donor load");
 auto* root=f.GetRootNode();if(!dynamic_cast<BSFadeNode*>(root))throw std::runtime_error("proven root must be BSFadeNode");
 auto originals=f.GetShapes();if(originals.empty())throw std::runtime_error("donor geometry missing");auto* prototype=originals.front();
 MatTransform initial;initial.scale=.001f;auto* axis=f.AddNode("AS_CirclePose",initial,root);axis->flags=14;
 std::map<std::string,NiNode*> groups;unsigned total=0;
 for(int fileIndex=3;fileIndex<argc;++fileIndex){NifFile input;if(input.Load(std::filesystem::path(argv[fileIndex])))throw std::runtime_error("input load");
  for(auto* old:input.GetShapes()){
   auto* oldParent=input.GetParentNode(old);if(!oldParent)throw std::runtime_error("input parent");
   const auto label=(fileIndex==4?std::string("Warm"):std::string{})+oldParent->name.get();
   if(!groups.contains(label)){auto* group=f.AddNode(label,MatTransform{},axis);group->flags=14;groups[label]=group;}
   auto* sh=f.CloneShape(prototype,"TTTD_"+label+"_"+std::to_string(total++));if(!sh)throw std::runtime_error("native shape clone");
   auto& h=f.GetHeader();auto id=h.GetBlockID(sh);if(auto* p=f.GetParentNode(sh))p->childRefs.RemoveBlockRef(id);groups[label]->childRefs.AddBlockRef(id);
   sh->transform=old->transform;sh->flags=14;
   const auto* verts=input.GetVertsForShape(old);const auto* uv=input.GetUvsForShape(old);const auto* normals=input.GetNormalsForShape(old);
   if(!verts||!uv||!normals)throw std::runtime_error("input geometry");
   f.SetVertsForShape(sh,*verts);f.SetUvsForShape(sh,*uv);f.SetNormalsForShape(sh,*normals);
   std::vector<Triangle> triangles;old->GetTriangles(triangles);sh->SetTriangles(triangles);
   std::vector<Color4> white(verts->size(),Color4(1,1,1,1));f.SetColorsForShape(sh,white);sh->UpdateBounds();
   auto* dst=dynamic_cast<BSEffectShaderProperty*>(f.GetShader(sh));auto* src=dynamic_cast<BSEffectShaderProperty*>(input.GetShader(old));
   if(!dst||!src)throw std::runtime_error("real effect shader");
   dst->sourceTexture=src->sourceTexture;dst->baseColor=src->baseColor;dst->baseColorScale=src->baseColorScale;dst->greyscaleTexture=src->greyscaleTexture;
   if(auto* a=f.GetAlphaProperty(sh))if(auto* b=input.GetAlphaProperty(old)){a->flags=b->flags;a->threshold=b->threshold;}
  }
 }
 for(auto* old:originals)f.DeleteShape(old);
 f.FinalizeData();NifSaveOptions options;options.optimize=false;options.sortBlocks=false;
 if(f.Save(std::filesystem::path(argv[2]),options))throw std::runtime_error("save");
 NifFile check;if(check.Load(std::filesystem::path(argv[2]))||!check.IsValid()||check.GetShapes().size()!=total||!dynamic_cast<BSFadeNode*>(check.GetRootNode()))throw std::runtime_error("readback");
 std::cout<<"TOAM_NATIVE_CLONE_PASS shapes="<<total<<" groups="<<groups.size()<<" root=BSFadeNode\n";return 0;
 }catch(const std::exception& ex){std::cerr<<ex.what()<<'\n';return 1;}}
