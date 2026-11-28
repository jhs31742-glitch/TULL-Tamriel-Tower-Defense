// Reuse the visible CP038 glow geometry's immutable GPU buffers. Every sprite
// owns its transform, shader material and alpha property; no shared mutation.
namespace flameSurface {
struct Card {RE::NiPointer<RE::BSGeometry> geometry;RE::NiPointer<RE::BSShaderProperty> property;};
struct State {RE::NiAVObject* root{};RE::NiPointer<RE::NiNode> holder;std::vector<Card> cards;bool rejected{};};
RE::NiPointer<RE::NiSourceTexture> fire,haze;
bool texture(RE::NiPointer<RE::NiSourceTexture>& dst,const char* path){
 if(dst)return true;RE::NiPointer<RE::NiTexture> loaded;RE::BSShaderManager::GetTexture(path,true,loaded,false);
 if(!loaded||!loaded->GetRTTI()||std::strcmp(loaded->GetRTTI()->GetName(),"NiSourceTexture"))return false;dst.reset(static_cast<RE::NiSourceTexture*>(loaded.get()));return true;
}
bool prepare(State& state,RE::ModelReferenceEffect* effect){
 auto* root=effect?effect->Get3D():nullptr;if(!root)return false;if(state.root==root)return !state.rejected;
 state={};state.root=root;state.rejected=true;
 auto reject=[&](const char* reason){SKSE::log::warn("FG_SURFACE_REJECT reason={} pixels=UNVERIFIED",reason);return false;};
 auto* axis=root->GetObjectByName("AS_BeamAxis");auto* source=root->GetObjectByName("BrightGlowMesh01:0");auto* g=source?source->AsGeometry():nullptr;
 if(effect->artObject3D.get()!=root||!axis||!axis->AsNode()||axis->GetRefCount()!=1||!g||g->controllers||g->collisionObject||g->GetGeometryRuntimeData().skinInstance)return reject("owned_source");
 if(!texture(fire,"textures\\TTTD\\CP054\\FG_FireFlipbook.dds")||!texture(haze,"textures\\TTTD\\CP038\\vaportile01.dds"))return reject("texture");
 RE::NiPointer<RE::NiNode> holder(RE::NiNode::Create(tttd::flameVisual::count));if(!holder)return reject("holder");holder->name="TTTD_FG_Sprites";
 std::vector<Card> cards;
 for(unsigned i=0;i<tttd::flameVisual::count;++i){
  RE::NiPointer<RE::NiObject> raw(g->Clone());if(!raw||raw.get()==g)return reject("geometry_clone");
  auto* copy=static_cast<RE::NiAVObject*>(raw.get())->AsGeometry();if(!copy||copy->parent||copy->controllers||copy->GetRTTI()!=g->GetRTTI()||copy->GetGeometryRuntimeData().skinInstance||std::memcmp(&g->GetGeometryRuntimeData().vertexDesc,&copy->GetGeometryRuntimeData().vertexDesc,sizeof(RE::BSGraphics::VertexDesc)))return reject("geometry_contract");
  std::vector<artMaterials::Entry> plan;if(!artMaterials::collect(copy,plan,{1,1,1},1)||plan.size()!=1)return reject("material_clone");
  auto* prop=static_cast<RE::BSEffectShaderProperty*>(plan[0].replacement.get());auto* mat=prop->GetMaterial();const bool smoke=i>=tttd::flameVisual::fireCount;
  if(prop->controllers)return reject("controller");mat->sourceTexture=smoke?haze:fire;mat->sourceTexturePath=mat->sourceTexture->name;
  mat->greyscaleTexture.reset();mat->greyscaleTexturePath="";
  mat->baseColor=smoke?RE::NiColorA{.22f,.2f,.18f,0}:RE::NiColorA{1,1,1,0};mat->baseColorScale=smoke?.6f:1.1f;mat->softFalloffDepth=0;
  prop->SetFlags(RE::BSShaderProperty::EShaderPropertyFlag8::kSoftEffect,false);prop->SetFlags(RE::BSShaderProperty::EShaderPropertyFlag8::kGrayscaleToPaletteColor,false);prop->SetFlags(RE::BSShaderProperty::EShaderPropertyFlag8::kGrayscaleToPaletteAlpha,false);
  auto* originalAlpha=g->GetGeometryRuntimeData().alphaProperty.get();if(!originalAlpha)return reject("alpha_source");RE::NiPointer<RE::NiObject> alphaRaw(originalAlpha->Clone());if(!alphaRaw||alphaRaw.get()==originalAlpha)return reject("alpha_clone");
  auto* alpha=static_cast<RE::NiAlphaProperty*>(alphaRaw.get());alpha->SetAlphaTesting(false);alpha->SetAlphaBlending(true);alpha->SetSrcBlendMode(RE::NiAlphaProperty::AlphaFunction::kSrcAlpha);alpha->SetDestBlendMode(smoke?RE::NiAlphaProperty::AlphaFunction::kInvSrcAlpha:RE::NiAlphaProperty::AlphaFunction::kOne);
  copy->name=std::format("TTTD_FG_{}",i).c_str();copy->GetGeometryRuntimeData().alphaProperty.reset(alpha);copy->GetGeometryRuntimeData().shaderProperty=plan[0].replacement;
  if(!prop->SetupGeometry(copy))return reject("setup_geometry");holder->AttachChild(copy,true);cards.push_back({RE::NiPointer<RE::BSGeometry>(copy),plan[0].replacement});
 }
 axis->AsNode()->AttachChild(holder.get(),true);if(holder->parent!=axis)return reject("attach");
 state.holder=holder;state.cards=std::move(cards);state.rejected=false;SKSE::log::info("FG_SURFACE_READY cards={} fire={} haze={} independentMaterials=true nativeEmissionDependency=false pixels=UNVERIFIED",state.cards.size(),tttd::flameVisual::fireCount,tttd::flameVisual::hazeCount);return true;
}
}
