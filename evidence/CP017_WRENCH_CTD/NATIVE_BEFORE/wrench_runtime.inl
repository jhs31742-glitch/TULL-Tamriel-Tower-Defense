struct WrenchSwing {
 bool active{},power{},sampled{};float remaining{};
 RE::NiPoint3 previous{};bool left{};
 Clock::time_point started{};
} wrenchSwing;
void beginWrenchSwing(bool left){
 auto* player=RE::PlayerCharacter::GetSingleton();if(!ready||!player||player->IsDead())return;
 auto* item=player->GetEquippedObject(left);auto* data=RE::TESDataHandler::GetSingleton();
 auto* tool=data->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);
 if(!tool||item!=tool)return;
 auto now=Clock::now();if(wrenchSwing.active&&now-wrenchSwing.started<std::chrono::milliseconds(150))return;
 wrenchSwing={};wrenchSwing.active=true;wrenchSwing.power=player->IsPowerAttacking();wrenchSwing.remaining=.32f;wrenchSwing.left=left;wrenchSwing.started=now;
 SKSE::log::info("WRENCH_SWING power={} left={}",wrenchSwing.power,left);
}
RE::NiAVObject* wrenchHead(RE::PlayerCharacter* player){
 auto* camera=RE::PlayerCamera::GetSingleton();const bool firstPerson=camera&&camera->IsInFirstPerson();
 for(bool first:{firstPerson,!firstPerson})if(auto* root=player->Get3D(first)){
  if(auto* head=root->GetObjectByName("TTTDWrenchHead"))return head;
 }
 return nullptr;
}
void tickWrench(RE::PlayerCharacter* player,float dt){
 if(!wrenchSwing.active)return;
 wrenchSwing.remaining-=dt;
 auto* tool=RE::TESDataHandler::GetSingleton()->LookupForm<RE::TESObjectWEAP>(tttd::forms::wrench,plugin);
 if(wrenchSwing.remaining<=0||!tool||player->GetEquippedObject(wrenchSwing.left)!=tool){wrenchSwing.active=false;return;}
 const auto playerPos=player->GetPosition();auto* head=wrenchHead(player);
 RE::NiPoint3 to,from;
 if(head){to=head->world.translate;from=wrenchSwing.sampled?wrenchSwing.previous:to;
  if(length(to-playerPos)>240||length(to-from)>160){wrenchSwing.active=false;return;}
 }else{
  // A short frontal strike fallback permits core testing if the equipped skeleton omits our node.
  // It still checks geometry/range/LOS and consumes only the earliest tower.
  from=playerPos;from.z+=80;
  to=from+RE::NiPoint3{std::sin(player->GetAngleZ())*155,std::cos(player->GetAngleZ())*155,0};
 }
 wrenchSwing.previous=to;wrenchSwing.sampled=true;
 Slot* hit=nullptr;float first=2;
 for(auto& slot:slots){auto turret=slot.turret.get();if(!turret||slot.left<=0)continue;
  if(turret->GetParentCell()!=player->GetParentCell()||length(turret->GetPosition()-playerPos)>220)continue;
  auto center=turret->GetPosition();center.z+=75;
  auto entry=tttd::sphereEntry(from,to,center,58.f);
  if(entry&&*entry<first&&clear(player,from,center)){first=*entry;hit=&slot;}
 }
 if(!hit)return;
 // Consume before applying effects: a cooled-down first tower never falls through to another one.
 wrenchSwing.active=false;auto ref=hit->turret.get();const auto id=ref?ref->GetFormID():0;
 if(wrenchSwing.power){retire(*hit);publish();SKSE::log::info("WRENCH_DISMANTLE turret={:08X}",id);return;}
 auto progress=currentGrowth();
 if(hit->buff.apply(progress,false)){
  repairProxy(*hit,progress);hit->left=hit->total=tttd::growth::lifetime(progress,hit->kind);publish();
  SKSE::log::info("WRENCH_BUFF turret={:08X} damageBonus={} buffSeconds={} life={}",id,hit->buff.amount,hit->buff.left,hit->left);
 }else SKSE::log::info("WRENCH_COOLDOWN turret={:08X} remaining={}",id,hit->buff.wrenchCD);
}
struct WrenchActionSink:RE::BSTEventSink<SKSE::ActionEvent>{
 RE::BSEventNotifyControl ProcessEvent(const SKSE::ActionEvent* event,RE::BSTEventSource<SKSE::ActionEvent>*)override{
  if(!event||event->type.get()!=SKSE::ActionEvent::Type::kWeaponSwing||event->actor!=RE::PlayerCharacter::GetSingleton())return RE::BSEventNotifyControl::kContinue;
  const bool left=event->slot.get()==SKSE::ActionEvent::Slot::kLeft;const auto generation=epoch.load();
  SKSE::GetTaskInterface()->AddTask([left,generation]{if(generation==epoch)beginWrenchSwing(left);});
  return RE::BSEventNotifyControl::kContinue;
 }
} wrenchActionSink;
