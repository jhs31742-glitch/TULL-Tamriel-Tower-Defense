#include "NifFile.hpp"
#include <filesystem>
#include <iostream>
#include <stdexcept>
using namespace nifly;
int wmain(int argc,wchar_t** argv){try{if(argc!=4)throw std::runtime_error("donor output kind");NifFile f;if(f.Load(std::filesystem::path(argv[1])))throw std::runtime_error("load");auto shapes=f.GetShapes();if(shapes.size()!=4)throw std::runtime_error("original four layers required");const std::string kind=std::filesystem::path(argv[3]).string();
for(unsigned k=0;k<4;++k){auto* sh=shapes[k];const auto* old=f.GetVertsForShape(sh);if(!old||old->size()!=1105)throw std::runtime_error("original 65x17 grid required");std::vector<Vector3> verts,normals;std::vector<Vector2> uvs;
 for(unsigned i=0;i<1105;++i){const float u=float(i%17)/16.f,v=float(i/17)/64.f;if(std::abs((*old)[i].y-8.f*float(i/17))>.01f)throw std::runtime_error("unexpected topology rows");verts.emplace_back(u-.5f,k*.001f,.5f-v);normals.emplace_back(0,-1,0);uvs.emplace_back(u,v);}
 f.SetVertsForShape(sh,verts);f.SetUvsForShape(sh,uvs);f.SetNormalsForShape(sh,normals);sh->transform=MatTransform{};sh->UpdateBounds();auto* shader=dynamic_cast<BSEffectShaderProperty*>(f.GetShader(sh));if(!shader)throw std::runtime_error("original effect shader required");const std::string file=k==0?"Blueprint_"+kind+".dds":k==1?"Blueprint_"+kind+"_Glow.dds":k==2?"Frame.dds":"Scan.dds";shader->sourceTexture="textures\\TTTD\\CP044\\"+file;shader->greyscaleTexture.get()="";shader->shaderFlags1=0x80000000u;shader->shaderFlags2=0x10u;const float alpha[4]{.83f,.16f,.4f,.17f};const float gain[4]{1.3f,1.1f,1.2f,1.4f};shader->baseColor=Color4(.4f,.88f,1.f,alpha[k]);shader->baseColorScale=gain[k];shader->softFalloffDepth=0;shader->textureClampMode=0;
 auto* a=f.GetAlphaProperty(sh);if(!a)throw std::runtime_error("alpha missing");a->flags=0x100d;a->threshold=0;
}NifSaveOptions o;o.optimize=false;o.sortBlocks=false;if(f.Save(std::filesystem::path(argv[2]),o))throw std::runtime_error("save");std::cout<<"EXISTING_BEAM_GRAPH_PANEL_LAYERS_SAVED\n";return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
