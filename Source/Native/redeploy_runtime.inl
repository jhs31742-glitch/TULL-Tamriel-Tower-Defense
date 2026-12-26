#include "tactical_fx.inl"
// Existing references move only after the whole formation has passed terrain/clearance checks.
void redeployFleet(){
 if(redeployCooldown>0){SKSE::log::info("REDEPLOY_REJECT cooldown={}",redeployCooldown);RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: Redeployment cooling down").data());return;}
 auto* player=RE::PlayerCharacter::GetSingleton();auto* cell=player?player->GetParentCell():nullptr;if(!player||!cell)return;
 std::vector<unsigned> moving;for(unsigned i=0;i<slots.size();++i){auto ref=slots[i].turret.get();if(chargeTickets[i]>=0){RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: Deployment is still preparing").data());return;}if(ref&&slots[i].left>0&&slots[i].proxyFiltered&&health(slots[i])>0&&ref->GetWorldspace()==player->GetWorldspace()&&(!cell->IsInteriorCell()||ref->GetParentCell()==cell))moving.push_back(i);}
 if(moving.empty()){RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: No deployed towers").data());return;}
 std::stable_sort(moving.begin(),moving.end(),[](unsigned a,unsigned b){return health(slots[a])>health(slots[b]);});
 const auto origin=player->GetPosition();const float yaw=player->GetAngleZ();const RE::NiPoint3 forward{std::sin(yaw),std::cos(yaw),0},right{std::cos(yaw),-std::sin(yaw),0};
 std::array<RE::NiPoint3,3> destinations;bool found=false;
 for(float radius:tttd::placementLimits::redeployRadii){
  const auto offsets=tttd::redeployFormation(static_cast<unsigned>(moving.size()),radius);bool ok=true;
  for(unsigned i=0;i<moving.size()&&ok;++i){const auto desired=origin+right*offsets[i].right+forward*offsets[i].forward;auto floor=groundNear(cell,desired);
   if(!floor||std::abs(floor->z-origin.z)>tttd::placementLimits::maximumHeightDifference||!clear(player,origin+RE::NiPoint3{0,0,50},*floor+RE::NiPoint3{0,0,50})||!clear(player,*floor+RE::NiPoint3{0,0,15},*floor+RE::NiPoint3{0,0,135})){ok=false;break;}
   for(const auto probe:std::array<RE::NiPoint3,4>{{{tttd::placementLimits::footprintProbe,0,0},{-tttd::placementLimits::footprintProbe,0,0},{0,tttd::placementLimits::footprintProbe,0},{0,-tttd::placementLimits::footprintProbe,0}}}){auto foot=groundNear(cell,*floor+probe);if(!foot||std::abs(foot->z-floor->z)>tttd::placementLimits::maximumFootStep){ok=false;break;}}
   if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* actor){if(actor&&actor!=player&&!proxyActor(actor)&&!actor->IsDead()&&!actor->IsDisabled()&&length(actor->GetPosition()-*floor)<tttd::placementLimits::actorClearance)ok=false;return RE::BSContainer::ForEachResult::kContinue;});
   destinations[i]=*floor;
  }if(ok){found=true;break;}
 }
 if(!found){RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: No safe formation space; towers unchanged").data());SKSE::log::info("REDEPLOY_REJECT terrain count={}",moving.size());return;}
 for(unsigned i=0;i<moving.size();++i){auto& s=slots[moving[i]];auto visual=s.turret.get();auto proxy=s.proxy.get();if(!visual||!proxy)return;}
 // Reuse owned references; only the purchased repair can change HP. Lifetime/buffs are preserved.
 const auto progress=currentGrowth();const float repair=tttd::growth::redeployRepairFraction(progress);
 for(unsigned i=0;i<moving.size();++i){auto& s=slots[moving[i]];auto visual=s.turret.get();auto proxy=s.proxy.get();visual->SetPosition(destinations[i]);visual->SetAngle({0,0,yaw});visual->Update3DPosition(true);proxy->SetPosition(destinations[i],true);if(auto* values=proxy->AsActorValueOwner()){const float amount=tttd::action::recovery(health(s),s.maxHealth,repair);if(amount>0)values->RestoreActorValue(RE::ActorValue::kHealth,amount);}
 s.yaw=0;s.target={};s.motionSampled=false;s.scan=0;SKSE::log::info("REDEPLOY slot={} currentHP={} remaining={} front={}",moving[i],health(s),s.left,i==0&&moving.size()==3);}
 tacticalFX::begin(false,destinations,static_cast<unsigned>(moving.size()));
 redeployCooldown=5;SKSE::log::info("REDEPLOY_SUCCESS cooldown=5 count={}",moving.size());publish();RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: Towers redeployed").data());
}

// Refund at most one occupied charge slot per tower, never bank overflow or detonate.
void recallFleet(){
 if(recallRemaining>0){SKSE::log::info("RECALL_REJECT cooldown={}",recallRemaining);RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: Recall cooling down").data());return;}
 const auto progress=currentGrowth();unsigned count=0;std::array<RE::NiPoint3,3> origins{};auto* receiver=RE::PlayerCharacter::GetSingleton();
 for(unsigned i=0;i<slots.size();++i){auto& s=slots[i];if(!s.turret.get()||s.left<=0||!s.proxyFiltered||health(s)<=0||chargeTickets[i]>=0)continue;
  {std::lock_guard lock(growthLock);const unsigned k=unsigned(s.kind);summonCharges.sync(progress.unlocked);summonCharges.refundOne(k);}
  if(auto ref=s.turret.get();ref&&receiver){
   auto* cell=receiver->GetParentCell();
   const bool same=cell&&ref->GetWorldspace()==receiver->GetWorldspace()&&(!cell->IsInteriorCell()||ref->GetParentCell()==cell);
   origins[count]=same?ref->GetPosition():receiver->GetPosition();
  }
  retire(s);++count;
 }
 if(count){tacticalFX::begin(true,origins,count);recallRemaining=tttd::growth::recallCooldown(progress);publish();SKSE::log::info("RECALL count={} cooldown={} overflow=false",count,recallRemaining);RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: Towers recalled").data());}
 else RE::SendHUDMessage::ShowHUDMessage(uiText("TTTD: No deployed towers to recall").data());
}
