// Approved A: authored gold overlays follow the actual articulated metal parts.
// Only per-reference NiAVObject pose/fade is changed; shared materials stay immutable.
namespace maintenanceA {
struct State {RE::ObjectRefHandle owner;RE::NiPointer<RE::NiAVObject> root;std::vector<RE::NiAVObject*> surfaces;RE::NiAVObject *contact{},*flow{};float age{},previous{};};
std::array<State,3> states;
void opacity(RE::NiAVObject* n,float a){if(!n)return;n->fadeAmount=a;n->SetAppCulled(a<=0);if(auto* node=n->AsNode())for(auto& c:node->GetChildren())if(c)opacity(c.get(),a);}
void show(RE::NiAVObject* n,float a){if(!n)return;n->local.scale=a>0?1.f:.001f;opacity(n,a);}
void stop(State& s){for(auto* n:s.surfaces)show(n,0);show(s.contact,0);show(s.flow,0);s={};}
void clear(){for(auto& s:states)stop(s);}
void retire(RE::ObjectRefHandle owner){for(auto& s:states)if(s.owner==owner)stop(s);}
void collect(State& s,RE::NiAVObject* n,unsigned depth=0){
 if(!n||depth>24)return;std::string_view name=n->name.c_str();
 if(name=="HTBuffAContact"){s.contact=n;return;}if(name=="HTBuffAFlow"){s.flow=n;return;}
 if(name.starts_with("HTBuffA")&&n->AsNode()){if(s.surfaces.size()<64)s.surfaces.push_back(n);return;}
 if(auto* node=n->AsNode())for(auto& child:node->GetChildren())if(child)collect(s,child.get(),depth+1);
}
void buff(Slot& slot,unsigned i,float dt){
 if(i>=states.size())return;auto& s=states[i];auto ref=slot.turret.get();auto* root=ref?ref->Get3D():nullptr;
 if(slot.buff.left<=0||!root){stop(s);return;}
 if(s.owner!=slot.turret||s.root.get()!=root){stop(s);s.owner=slot.turret;s.root.reset(root);collect(s,root);SKSE::log::info("BUFF_A_READY owner={:08X} surfaces={} contact={} flow={} pixels=UNVERIFIED",ref->GetFormID(),s.surfaces.size(),bool(s.contact),bool(s.flow));}
 if(slot.buff.left>s.previous+.1f)s.age=0;s.previous=slot.buff.left;s.age+=std::clamp(dt,0.f,.1f);
 float fade=std::min(1.f,slot.buff.left/.45f),pulse=.65f+.35f*std::pow(std::sin(s.age*3.f),2.f);
 for(std::size_t k=0;k<s.surfaces.size();++k){float wave=std::clamp((s.age-.06f-float(k)*.025f)/.16f,0.f,1.f);show(s.surfaces[k],wave*pulse*fade);}
 show(s.contact,std::max(0.f,1-s.age/.22f));show(s.flow,std::clamp((s.age-.04f)/.08f,0.f,1.f)*std::max(0.f,1-s.age/.65f));
 RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);
}
}
