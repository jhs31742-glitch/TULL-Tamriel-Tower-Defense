// Main-thread samples of actor base motion. Animation/bone movement is deliberately
// excluded from velocity so a dragon's flapping wings cannot produce false lead.
void sampleTargetMotion(Slot& slot,RE::Actor* actor,float elapsed){
 if(!actor){slot.motionSampled=false;slot.targetVelocity={};slot.motionTarget={};return;}
 const auto position=actor->GetPosition();const auto handle=actor->GetHandle();
 if(slot.motionSampled&&handle==slot.motionTarget&&elapsed>.001f&&elapsed<.25f){
  auto velocity=(position-slot.previousTargetPosition)*(1.f/elapsed);
  if(length(velocity)<=2500)slot.targetVelocity=slot.targetVelocity*.5f+velocity*.5f;else slot.targetVelocity={};
 }else slot.targetVelocity={};
 slot.previousTargetPosition=position;slot.motionTarget=handle;slot.motionSampled=true;
}
RE::NiPoint3 predictedTarget(const Slot& slot,RE::Actor* actor,const tttd::TurretProfile& profile,const RE::NiPoint3& origin,float g){
 const auto point=profile.trajectory==tttd::Trajectory::HighArc?targetPoint(actor,profile):slot.aimPoint;if(slot.kind==tttd::TurretKind::Heavy)return point;
 if(profile.trajectory==tttd::Trajectory::HighArc){
  auto predicted=point;for(unsigned i=0;i<3;++i){auto d=predicted-origin;auto arc=slot.lowArc?tttd::coveredLob(std::hypot(d.x,d.y),d.z,g):tttd::limitedLob(std::hypot(d.x,d.y),d.z,g);if(!arc)return point;predicted=point+slot.targetVelocity*std::min(arc->time,2.5f);}return predicted;
 }
 auto* projectile=shotProjectiles[static_cast<unsigned>(slot.kind)];const float speed=projectile?projectile->data.speed:profile.projectileSpeed;
 return point+slot.targetVelocity*tttd::interceptTime(point-origin,slot.targetVelocity,speed);
}
