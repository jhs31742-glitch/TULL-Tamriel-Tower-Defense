// TOAM CircleTint ownership rules, restricted to owned effect-shader geometry.
// Never recolor a model database prototype or another instance's material.
namespace artMaterials {
struct Entry {RE::BSGeometry* geometry{};RE::NiPointer<RE::BSShaderProperty> original,replacement;float gain{};};
struct State {bool attempted{};std::vector<Entry> entries;};
bool collect(RE::NiAVObject* object,std::vector<Entry>& plan,RE::NiColor color,float gain,unsigned depth=0){
 if(!object||depth>24||plan.size()>128)return false;
 if(depth&&object->GetRefCount()!=1)return false;
 if(auto* g=object->AsGeometry()){
  auto* p=g->GetGeometryRuntimeData().shaderProperty.get();if(!p||!p->GetRTTI()||std::strcmp(p->GetRTTI()->GetName(),"BSEffectShaderProperty"))return true;
  auto* source=static_cast<RE::BSEffectShaderProperty*>(p);auto* m=source->GetMaterial();if(!m)return false;
  RE::NiPointer<RE::NiObject> raw(p->Clone());if(!raw||raw.get()==p||!raw->GetRTTI()||std::strcmp(raw->GetRTTI()->GetName(),"BSEffectShaderProperty"))return false;
  auto* copy=static_cast<RE::BSEffectShaderProperty*>(raw.get());copy->SetMaterial(m,true);auto* cm=copy->GetMaterial();if(!cm||cm==m||!cm->DoIsCopy(m)||copy->flags!=p->flags)return false;
  auto* a=p->controllers.get();auto* b=copy->controllers.get();unsigned count=0;
  while(a&&b){if(++count>32||a==b||b->target!=copy)return false;a=a->GetNext();b=b->GetNext();}if(a||b)return false;
  float high=std::max({m->baseColor.red,m->baseColor.green,m->baseColor.blue,.35f});cm->baseColor.red=high*color.red;cm->baseColor.green=high*color.green;cm->baseColor.blue=high*color.blue;
  plan.push_back({g,RE::NiPointer<RE::BSShaderProperty>(p),RE::NiPointer<RE::BSShaderProperty>(copy),m->baseColorScale*gain});
 }
 if(auto* n=object->AsNode())for(auto& c:n->GetChildren())if(c&&!collect(c.get(),plan,color,gain,depth+1))return false;
 return true;
}
void apply(State& state,RE::ModelReferenceEffect* effect,RE::NiColor color,float gain,unsigned slot){
 if(!state.attempted){state.attempted=true;auto* root=effect?effect->Get3D():nullptr;if(!root)return;
  unsigned edges=0;if(root->parent)for(auto& c:root->parent->GetChildren())if(c.get()==root)++edges;
  unsigned expected=1u+unsigned(root->parent!=nullptr)+unsigned(effect->hitEffectArtData.attachedArt.get()==root)+unsigned(effect->hitEffectArtData.current3DRoot.get()==root);
  std::vector<Entry> plan;
  const char* reason=effect->artObject3D.get()!=root?"effect_root":edges!=unsigned(root->parent!=nullptr)?"parent_edge":root->GetRefCount()!=expected?"root_refs":!collect(root,plan,color,gain)?"child_or_material_clone":plan.empty()?"no_effect_shader":nullptr;
  if(reason){SKSE::log::warn("ART_MATERIAL_PRIVATE_REJECT slot={} reason={} original_retained=true",slot,reason);return;}
  for(auto& e:plan)if(e.geometry->GetGeometryRuntimeData().shaderProperty.get()!=e.original.get())return;
  std::size_t assigned=0;bool ok=true;
  for(auto& e:plan){e.geometry->GetGeometryRuntimeData().shaderProperty=e.replacement;++assigned;if(!e.replacement->SetupGeometry(e.geometry)){ok=false;break;}}
  if(!ok){for(std::size_t i=0;i<assigned;++i)plan[i].geometry->GetGeometryRuntimeData().shaderProperty=plan[i].original;return;}
  state.entries=std::move(plan);SKSE::log::info("ART_MATERIAL_PRIVATE_READY slot={} properties={} pixels=UNVERIFIED",slot,state.entries.size());
 }
 for(auto& e:state.entries)if(e.geometry->GetGeometryRuntimeData().shaderProperty.get()==e.replacement.get())static_cast<RE::BSEffectShaderProperty*>(e.replacement.get())->GetMaterial()->baseColorScale=e.gain;
}
}
