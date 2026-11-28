// Private charge layers use the proven Beam resource and immutable geometry.
// The approved core/two guide rings/outer glow are baked into folded textures.
namespace chargeSurface {
constexpr std::array<const char*,4> names{"Rapid","Heavy","LongRange","Howitzer"};
constexpr std::array<const char*,4> layers{"BEAM_Core_Mesh","BEAM_GlowIn_Mesh","BEAM_GlowShell_Mesh","BEAM_Halo_Mesh"};
struct State {RE::NiAVObject* root{};std::vector<artMaterials::Entry> materials;bool rejected{};Clock::time_point nextAttempt{};};
std::array<RE::NiPointer<RE::NiSourceTexture>,4> textures;
bool textureSet(unsigned){
 for(unsigned k=0;k<4;++k)if(!textures[k]){const auto path=std::format("textures\\TTTD\\CP051\\Charge_{}_Folded.dds",k);RE::NiPointer<RE::NiTexture> loaded;RE::BSShaderManager::GetTexture(path.c_str(),true,loaded,false);if(!loaded||!loaded->GetRTTI()||std::strcmp(loaded->GetRTTI()->GetName(),"NiSourceTexture")){SKSE::log::error("CHARGE_TEXTURE_REJECT path={}",path);return false;}textures[k].reset(static_cast<RE::NiSourceTexture*>(loaded.get()));}return true;
}
bool prepare(State& state,RE::ModelReferenceEffect* effect,unsigned kind){
 auto* root=effect?effect->Get3D():nullptr;if(!root||kind>=2)return false;
 const auto now=Clock::now();if(state.root==root){if(!state.rejected)return true;if(now<state.nextAttempt)return false;}state={};state.root=root;state.rejected=true;state.nextAttempt=now+std::chrono::seconds(1);
 auto reject=[&](const char* why){SKSE::log::warn("CHARGE_SURFACE_REJECT kind={} reason={} shared_original_untouched=true",kind,why);return false;};
 auto* node=root->AsNode();if(!node||effect->artObject3D.get()!=root||root->controllers||root->collisionObject)return reject("root");
 unsigned edges=0;if(root->parent)for(auto& c:root->parent->GetChildren())if(c.get()==root)++edges;
 const auto expected=1u+unsigned(root->parent!=nullptr)+unsigned(effect->hitEffectArtData.attachedArt.get()==root)+unsigned(effect->hitEffectArtData.current3DRoot.get()==root);
 if(edges!=unsigned(root->parent!=nullptr)||root->GetRefCount()!=expected||node->GetChildren().size()>16)return reject("root_ownership");
 if(!textureSet(kind))return reject("texture");
 std::unordered_set<RE::NiAVObject*> originals,copies;
 auto audit=[&](auto&& self,RE::NiAVObject* n,unsigned depth)->bool{
  if(!n||depth>24||originals.size()>128||n->controllers||n->collisionObject||!originals.insert(n).second)return false;
  if(auto* g=n->AsGeometry())if(g->GetGeometryRuntimeData().skinInstance)return false;
  if(auto* a=n->AsNode())for(auto& child:a->GetChildren())if(child&&!self(self,child.get(),depth+1))return false;return true;
 };
 for(auto& child:node->GetChildren())if(child&&(child->parent!=node||child->GetRefCount()!=1||!audit(audit,child.get(),0)))return reject("source_branch");
 struct Branch{unsigned index;RE::NiPointer<RE::NiAVObject> old,replacement;};std::vector<Branch> branches;
 auto pair=[&](auto&& self,RE::NiAVObject* a,RE::NiAVObject* b,unsigned depth)->bool{
  if(!a||!b||a==b||depth>24||originals.contains(b)||!copies.insert(b).second||b->GetRefCount()!=1||b->controllers||b->collisionObject||a->name!=b->name||a->GetRTTI()!=b->GetRTTI())return false;
  b->local=a->local;b->fadeAmount=a->fadeAmount;
  if(auto* ag=a->AsGeometry()){auto* bg=b->AsGeometry();if(!bg||bg->GetGeometryRuntimeData().skinInstance||std::memcmp(&ag->GetGeometryRuntimeData().vertexDesc,&bg->GetGeometryRuntimeData().vertexDesc,sizeof(RE::BSGraphics::VertexDesc)))return false;}
  if(auto* an=a->AsNode()){auto* bn=b->AsNode();if(!bn||an->GetChildren().size()!=bn->GetChildren().size())return false;for(unsigned i=0;i<an->GetChildren().size();++i){auto* ac=an->GetChildren()[i].get();auto* bc=bn->GetChildren()[i].get();if(bool(ac)!=bool(bc)||(ac&&(bc->parent!=bn||!self(self,ac,bc,depth+1))))return false;}}
  return true;
 };
 std::vector<artMaterials::Entry> plan;
 for(unsigned i=0;i<node->GetChildren().size();++i)if(auto* child=node->GetChildren()[i].get()){
  RE::NiPointer<RE::NiObject> raw(child->Clone());if(!raw||raw.get()==child||!raw->GetRTTI()||std::strcmp(raw->GetRTTI()->GetName(),child->GetRTTI()->GetName()))return reject("branch_clone");
  RE::NiPointer<RE::NiAVObject> copy(static_cast<RE::NiAVObject*>(raw.get()));raw.reset();
  if(copy->parent||!pair(pair,child,copy.get(),0)||!artMaterials::collect(copy.get(),plan,{1.f,1.f,1.f},1.f))return reject("private_geometry_material");
  branches.push_back({i,RE::NiPointer<RE::NiAVObject>(child),copy});
 }
 if(plan.size()!=4)return reject("four_layers");
 for(auto& entry:plan){unsigned k=0;for(;k<4;++k)if(entry.geometry->name==layers[k])break;if(k==4)return reject("layer_name");
  auto* property=static_cast<RE::BSEffectShaderProperty*>(entry.replacement.get());auto* m=property->GetMaterial();
  m->sourceTexture=textures[k];m->sourceTexturePath=m->sourceTexture->name;m->greyscaleTexture.reset();m->greyscaleTexturePath="";
  const RE::NiColor color=kind?RE::NiColor{.24f,.72f,1.f}:RE::NiColor{1.f,.52f,.09f};m->baseColor.red=color.red;m->baseColor.green=color.green;m->baseColor.blue=color.blue;m->baseColor.alpha=std::array{.95f,.95f,.8f,.18f}[k];m->baseColorScale=std::array{3.4f,2.f,1.8f,1.4f}[k];m->softFalloffDepth=0;
  property->SetFlags(RE::BSShaderProperty::EShaderPropertyFlag8::kSoftEffect,false);
  entry.geometry->GetGeometryRuntimeData().shaderProperty=entry.replacement;
  if(!entry.replacement->SetupGeometry(entry.geometry))return reject("setup_geometry");
 }
 for(auto& branch:branches)if(node->GetChildren()[branch.index].get()!=branch.old.get())return reject("commit_edge");
 for(auto& branch:branches)node->SetAt(branch.index,branch.replacement.get());
 for(auto& branch:branches)if(node->GetChildren()[branch.index].get()!=branch.replacement.get()||branch.replacement->parent!=node){for(auto& restore:branches)node->SetAt(restore.index,restore.old.get());return reject("commit_attach");}
 state.materials=std::move(plan);state.rejected=false;SKSE::log::info("CHARGE_SURFACE_READY kind={} path=CP031_Beam privateBranches=true foldedTextures=4 pixels=UNVERIFIED",kind);return true;
}
}
