// CP179: approved 0.90s natural shader baked into standalone frames. Every sprite
// owns its transform, shader material and alpha property; no shared mutation.
namespace blastSurface {
struct Card {RE::NiPointer<RE::BSGeometry> geometry;RE::NiPointer<RE::BSShaderProperty> property;unsigned frame{};};
struct State {RE::NiAVObject* root{};RE::NiPointer<RE::NiNode> holder;std::vector<Card> cards;bool rejected{},sampled{},frameRejectLogged{};};
std::array<RE::NiPointer<RE::NiSourceTexture>,tttd::blastVisual::frameCount> fireFrames;RE::NiPointer<RE::NiSourceTexture> haze;
bool texture(RE::NiPointer<RE::NiSourceTexture>& dst,const char* path){
 if(dst)return true;RE::NiPointer<RE::NiTexture> loaded;RE::BSShaderManager::GetTexture(path,true,loaded,false);
 if(!loaded||!loaded->GetRTTI()||std::strcmp(loaded->GetRTTI()->GetName(),"NiSourceTexture"))return false;dst.reset(static_cast<RE::NiSourceTexture*>(loaded.get()));return true;
}
bool prepare(State& state,RE::ModelReferenceEffect* effect){
 auto* root=effect?effect->Get3D():nullptr;if(!root)return false;if(state.root==root)return !state.rejected;
 state={};state.root=root;state.rejected=true;
 auto reject=[&](const char* reason){SKSE::log::warn("BLAST_SURFACE_REJECT reason={} pixels=UNVERIFIED",reason);return false;};
 auto* axis=root->GetObjectByName("TTTD_BlastAxis");auto* source=root->GetObjectByName("TTTD_BlastSeed:0");auto* g=source?source->AsGeometry():nullptr;
 if(effect->artObject3D.get()!=root||!axis||!axis->AsNode()||axis->GetRefCount()!=1||!g||g->controllers||g->collisionObject||g->GetGeometryRuntimeData().skinInstance)return reject("owned_source");
 for(unsigned frame=0;frame<fireFrames.size();++frame){const auto path=std::format("textures\\TTTD\\CP179\\BurstFrame_{:02}.dds",frame);if(!texture(fireFrames[frame],path.c_str()))return reject("frame_texture");}

 RE::NiPointer<RE::NiNode> holder(RE::NiNode::Create(tttd::blastVisual::count));if(!holder)return reject("holder");holder->name="TTTD_BLAST_Sprites";
 // NiAlphaProperty::Clone may deliberately return the original. Use the engine
 // deep-copy operation, then keep two immutable blend states per effect instance.
 auto* originalAlpha=g->GetGeometryRuntimeData().alphaProperty.get();if(!originalAlpha)return reject("alpha_source");
 const auto sourceAlphaFlags=originalAlpha->alphaFlags;const auto sourceThreshold=originalAlpha->alphaThreshold;
 RE::NiPointer<RE::NiAlphaProperty> blend[2];
 for(unsigned k=0;k<2;++k){
  RE::NiPointer<RE::NiObject> raw;originalAlpha->CreateDeepCopy(raw);
  if(!raw)return reject(k?"haze_alpha_deepcopy_null":"fire_alpha_deepcopy_null");
  if(raw.get()==originalAlpha)return reject(k?"haze_alpha_deepcopy_shared":"fire_alpha_deepcopy_shared");
  if(!raw->GetRTTI()||std::strcmp(raw->GetRTTI()->GetName(),"NiAlphaProperty"))return reject("alpha_deepcopy_type");
  auto* alpha=static_cast<RE::NiAlphaProperty*>(raw.get());if(alpha->controllers||alpha->extraDataSize)return reject("alpha_deepcopy_extra_state");
  alpha->SetAlphaTesting(false);alpha->SetAlphaBlending(true);alpha->SetSrcBlendMode(RE::NiAlphaProperty::AlphaFunction::kSrcAlpha);alpha->SetDestBlendMode(RE::NiAlphaProperty::AlphaFunction::kInvSrcAlpha);blend[k].reset(alpha);
 }
 if(blend[0].get()==blend[1].get())return reject("alpha_deepcopy_cross_shared");
 if(originalAlpha->alphaFlags!=sourceAlphaFlags||originalAlpha->alphaThreshold!=sourceThreshold)return reject("alpha_source_mutated");
 SKSE::log::info("BLAST_ALPHA_READY strategy=ENGINE_DEEP_COPY distinctFromSource=true fire=SRC_ALPHA_INV_SRC_ALPHA haze=SRC_ALPHA_INV_SRC_ALPHA immutablePerEffect=true");
 std::vector<Card> cards;
 for(unsigned i=0;i<tttd::blastVisual::count;++i){
  RE::NiPointer<RE::NiObject> raw(g->Clone());if(!raw||raw.get()==g)return reject("geometry_clone");
  auto* copy=static_cast<RE::NiAVObject*>(raw.get())->AsGeometry();if(!copy||copy->parent||copy->controllers||copy->GetRTTI()!=g->GetRTTI()||copy->GetGeometryRuntimeData().skinInstance||std::memcmp(&g->GetGeometryRuntimeData().vertexDesc,&copy->GetGeometryRuntimeData().vertexDesc,sizeof(RE::BSGraphics::VertexDesc)))return reject("geometry_contract");
  std::vector<artMaterials::Entry> plan;if(!artMaterials::collect(copy,plan,{1,1,1},1)||plan.size()!=1)return reject("material_clone");
  auto* prop=static_cast<RE::BSEffectShaderProperty*>(plan[0].replacement.get());auto* mat=prop->GetMaterial();const bool smoke=i>=tttd::blastVisual::fireCount;
  if(prop->controllers)return reject("controller");mat->sourceTexture=smoke?haze:fireFrames[0];mat->sourceTexturePath=mat->sourceTexture->name;
  mat->greyscaleTexture.reset();mat->greyscaleTexturePath="";
  for(unsigned channel=0;channel<2;++channel){mat->texCoordScale[channel]={1,1};mat->texCoordOffset[channel]={0,0};}
  // Standard alpha fire and neutral smoke; no refraction torus or yellow streak layer.
  mat->baseColor=smoke?RE::NiColorA{.32f,.29f,.27f,0}:RE::NiColorA{1,1,1,0};mat->baseColorScale=1.f;mat->softFalloffDepth=0;
  prop->SetFlags(RE::BSShaderProperty::EShaderPropertyFlag8::kSoftEffect,false);prop->SetFlags(RE::BSShaderProperty::EShaderPropertyFlag8::kGrayscaleToPaletteColor,false);prop->SetFlags(RE::BSShaderProperty::EShaderPropertyFlag8::kGrayscaleToPaletteAlpha,false);
  copy->name=std::format("TTTD_BLAST_{}",i).c_str();copy->GetGeometryRuntimeData().alphaProperty=blend[smoke?1:0];copy->GetGeometryRuntimeData().shaderProperty=plan[0].replacement;
  if(!prop->SetupGeometry(copy))return reject("setup_geometry");holder->AttachChild(copy,true);cards.push_back({RE::NiPointer<RE::BSGeometry>(copy),plan[0].replacement});
 }
 axis->AsNode()->AttachChild(holder.get(),true);if(holder->parent!=axis)return reject("attach");
 state.holder=holder;state.cards=std::move(cards);state.rejected=false;SKSE::log::info("BLAST_FRAME_READY sources=90 standaloneFrames=true identityUV=true blend=STANDARD_ALPHA");SKSE::log::info("BLAST_SURFACE_READY cards={} fire={} haze={} independentMaterials=true nativeEmissionDependency=false pixels=UNVERIFIED",state.cards.size(),tttd::blastVisual::fireCount,tttd::blastVisual::hazeCount);return true;
}
bool selectFrame(State& state,Card& card,unsigned index){
 if(index>=fireFrames.size())return false;if(index==card.frame)return true;
 auto* prop=static_cast<RE::BSEffectShaderProperty*>(card.property.get());auto* mat=prop->GetMaterial();mat->sourceTexture=fireFrames[index];mat->sourceTexturePath=mat->sourceTexture->name;
 // Rebuild the geometry binding only when its texture changes. No animated UVs.
 if(!prop->SetupGeometry(card.geometry.get())){if(!state.frameRejectLogged){state.frameRejectLogged=true;SKSE::log::warn("BLAST_FRAME_BIND_REJECT frame={} pixels=UNVERIFIED",index);}return false;}
 card.frame=index;return true;
}
}
