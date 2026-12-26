// Dedicated player-owned presentation. Never shares attack leases or applies damage.
bool wheelBlockedContext();
namespace installationHologram {
std::array<RE::BGSArtObject*,4> forms{};RE::SpellItem* installationSpell{};
struct Lease{RE::NiPointer<RE::ModelReferenceEffect> effect;float wait{},poseFailure{};bool pending{},retiring{},posed{};blueprintSurface::State surface;};
std::array<Lease,4> leases{};std::array<float,4> retry{};Clock::time_point nextIdleScan{};
tttd::hologram::Layout layout=tttd::hologram::defaults();std::filesystem::file_time_type layoutStamp{};bool stampKnown{};float filePoll{};RE::TESObjectCELL* ownerCell{};bool hadView{},lastFirst{};
void finish(Lease& s){if(s.effect)s.effect->finished=true;s={};}
void clear(){for(auto& s:leases){if(s.effect)finish(s);else if(s.pending)s.retiring=true;}retry={};ownerCell=nullptr;hadView=false;}
void pollLayout(float dt){filePoll-=dt;if(filePoll>0)return;filePoll=1.f;if(panelSettingsPath.empty())return;const auto path=panelSettingsPath.parent_path()/L"TTTD_Hologram_Layout.json";std::error_code ec;const auto stamp=std::filesystem::last_write_time(path,ec);if(ec)return;if(stampKnown&&stamp==layoutStamp)return;layoutStamp=stamp;stampKnown=true;
 try{const auto bytes=std::filesystem::file_size(path);if(bytes>1024*1024)throw std::runtime_error("layout exceeds 1MiB");std::ifstream in(path,std::ios::binary);if(!in)throw std::runtime_error("layout open failed");std::string text((std::istreambuf_iterator<char>(in)),{});auto candidate=tttd::hologram::parseLayout(text);layout=candidate;const auto& a=layout.views[0];const auto& b=layout.views[1];SKSE::log::info("HOLO_LAYOUT_ACCEPT first={},{},{} third={},{},{} width={} height={}",a.position[0],a.position[1],a.position[2],b.position[0],b.position[1],b.position[2],b.size[0],b.size[2]);}
 catch(const std::exception& error){SKSE::log::warn("HOLO_LAYOUT_REJECT previous_valid_retained=true reason={}",error.what());}
}
void resolve(RE::TESDataHandler* data){constexpr std::array<const char*,4> names{"Rapid","Heavy","LongRange","Howitzer"};installationSpell=data->LookupForm<RE::SpellItem>(0x81c,plugin);for(unsigned i=0;i<4;++i){forms[i]=data->LookupForm<RE::BGSArtObject>(0x850+i,plugin);const std::string expected="TTTD\\CP031\\Beam.nif";if(forms[i]&&(!forms[i]->GetModel()||expected!=forms[i]->GetModel())){SKSE::log::error("HOLO_MODEL_MISMATCH kind={} expected={}",i,expected);forms[i]=nullptr;}SKSE::log::info("HOLO_FORM kind={} ready={} path={} gate=HOLOGRAM_ONLY",i,forms[i]!=nullptr,expected);}filePoll=0;pollLayout(0);}
bool eligible(RE::PlayerCharacter* p){if(!p||p->IsDead()||!p->Get3D(false)||!p->GetParentCell()||!p->AsActorState())return false;if(wheelVisible&&!wheelEditor)return true;if(!p->AsActorState()->IsWeaponDrawn())return false;for(bool left:{false,true}){auto* equipped=p->GetEquippedObject(left);if(installationSpell&&equipped==installationSpell)return true;}return false;}
bool pose(Lease& s,RE::PlayerCharacter* player,bool first,unsigned kind){auto* root=s.effect?s.effect->Get3D():nullptr;if(!root)return false;if(!blueprintSurface::prepare(s.surface,s.effect.get(),kind)){approvedVfx::alpha(root,0);return false;}RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);auto* axis=root->GetObjectByName("AS_BeamAxis");if(!axis||!axis->parent)return false;
 const auto point=player->GetPosition();const auto p=tttd::hologram::worldPose(layout.views[first?0:1],{point.x,point.y,point.z},player->GetAngleZ());RE::NiTransform desired;desired.translate={p.position[0],p.position[1],p.position[2]};desired.scale=p.scale;for(unsigned c=0;c<3;++c)for(unsigned r=0;r<3;++r)desired.rotate.entry[r][c]=p.axes[c][r];auto local=tttd::artLocalPose(axis->parent->world,desired);if(!local)return false;axis->local=*local;
 // Preserve proven TOAM geometry in the resource. Flatten its cylinder into
 // a rectangular panel on the private instance; projected UV removes curvature.
 constexpr std::array names{"BEAM_Core_Mesh","BEAM_GlowIn_Mesh","BEAM_GlowShell_Mesh","BEAM_Halo_Mesh"};
 constexpr std::array radii{.416f,1.04f,1.6f,1.92f};
 for(unsigned k=0;k<4;++k)if(auto* mesh=root->GetObjectByName(names[k])){
  mesh->local.translate={0,float(k)*.001f,-.5f};mesh->local.scale=1;
  for(auto& row:mesh->local.rotate.entry)for(float& v:row)v=0;
  mesh->local.rotate.entry[0][0]=1.f/(2*radii[k]);
  mesh->local.rotate.entry[2][1]=1.f/512.f;
  mesh->local.rotate.entry[1][2]=.0001f/radii[k];
  if(k==3)mesh->local.translate.z+=.44f-.88f*std::fmod(s.wait*.35f,1.f);
 }
 approvedVfx::alpha(root,1.f);root->Update(update);root->UpdateWorldBound();return true;
}
void tick(RE::PlayerCharacter* player,float dt,bool allowed){if(!std::isfinite(dt)||dt<=0)return;dt=std::min(dt,.1f);pollLayout(dt);auto* pc=RE::PlayerCamera::GetSingleton();const unsigned kind=std::min(selectedKind,3u);const bool wanted=panelSettings.hologramDisplay&&allowed&&pc&&pc->cameraRoot&&eligible(player)&&!wheelBlockedContext();const bool first=pc&&pc->IsInFirstPerson();
 if(player&&ownerCell&&ownerCell!=player->GetParentCell())clear();if(wanted){ownerCell=player->GetParentCell();if(!hadView||first!=lastFirst){SKSE::log::info("HOLO_CAMERA firstPerson={} kind={}",first,kind);lastFirst=first;hadView=true;}}else hadView=false;
 for(unsigned i=0;i<4;++i){auto& s=leases[i];retry[i]=std::max(0.f,retry[i]-dt);if(s.pending||s.effect)s.wait+=dt;if((!wanted||i!=kind)&&(s.pending||s.effect)){if(s.effect)finish(s);else s.retiring=true;}}
 // Scan only our four dedicated forms. Late and duplicate effects are retired,
 // including after holster/reset; they cannot become a ghost panel later.
 const auto scanNow=Clock::now();const bool hasWork=wanted||std::any_of(leases.begin(),leases.end(),[](const auto& s){return s.pending||s.effect||s.retiring;});
 if(hasWork||scanNow>=nextIdleScan){nextIdleScan=scanNow+std::chrono::seconds(1);if(auto* lists=RE::ProcessLists::GetSingleton())lists->ForEachModelEffect([&](RE::ModelReferenceEffect* effect){if(!effect||effect->finished||!player||effect->target.get().get()!=player)return RE::BSContainer::ForEachResult::kContinue;for(unsigned i=0;i<4;++i)if(forms[i]&&effect->artObject==forms[i]){auto& s=leases[i];if(!wanted||i!=kind||s.retiring){effect->finished=true;if(s.effect.get()==effect||!s.effect)s={};}else if(!s.effect){s.effect.reset(effect);s.pending=false;SKSE::log::info("HOLO_EFFECT kind={} has3D={}",i,effect->Get3D()!=nullptr);}else if(s.effect.get()!=effect)effect->finished=true;break;}return RE::BSContainer::ForEachResult::kContinue;});}
 for(unsigned i=0;i<4;++i){auto& s=leases[i];if(s.retiring){if(s.wait>=2.2f)s={};continue;}if(s.effect&&s.effect->finished){s={};retry[i]=.5f;continue;}if(s.effect){s.effect->lifetime=s.effect->age+2.f;if(wanted&&i==kind&&pose(s,player,first,i)){s.poseFailure=0;if(!s.posed){s.posed=true;const auto& v=layout.views[first?0:1];SKSE::log::info("HOLO_FIRST_POSE kind={} firstPerson={} local={},{},{} scale={} width={} height={} pixels=UNVERIFIED",i,first,v.position[0],v.position[1],v.position[2],v.scale,v.size[0],v.size[2]);}}else if((s.poseFailure+=dt)>=8.f){auto* root=s.effect?s.effect->Get3D():nullptr;SKSE::log::warn("HOLO_POSE_TIMEOUT kind={} has3D={} axis={} cloneTask={}",i,root!=nullptr,root&&root->GetObjectByName("AS_BeamAxis"),s.effect&&bool(s.effect->cloneTask));finish(s);retry[i]=5;}}else if(s.pending&&s.wait>=2.2f){SKSE::log::warn("HOLO_REQUEST_TIMEOUT kind={}",i);s={};retry[i]=5;}}
 if(wanted&&forms[kind]){auto& s=leases[kind];if(!s.pending&&!s.effect&&!s.retiring&&retry[kind]<=0){s={};s.pending=true;approvedVfx::submit(player,forms[kind]);SKSE::log::info("HOLO_REQUEST kind={} firstPerson={} scope=PLAYER_PRESENTATION",kind,first);}}
}
}
