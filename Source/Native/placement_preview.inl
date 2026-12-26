// Main-thread camera ray and perspective ground ring. No actor is spawned for aiming.
std::string placementPreview(RE::PlayerCharacter* player,RE::NiCamera* camera){
 if(!panelSettings.placementPreview||!player||!camera||!player->AsActorState()||!player->AsActorState()->IsWeaponDrawn())return {};
 auto* install=RE::TESDataHandler::GetSingleton()->LookupForm<RE::SpellItem>(0x81C,plugin);if(!install)return {};
 bool equipped=false;for(bool left:{false,true})if(player->GetEquippedObject(left)==install)equipped=true;if(!equipped)return {};
 RE::NiPoint3 origin,direction;if(!camera->WindowPointToRay(500,500,origin,direction,1000,1000))return {};const float norm=length(direction);if(norm<.01f)return {};direction=direction*(1/norm);
 auto* cell=player->GetParentCell();auto* physics=cell?cell->GetbhkWorld():nullptr;auto* world=physics?physics->GetWorld1():nullptr;if(!world)return {};const auto end=origin+direction*6500;const float scale=RE::bhkWorld::GetWorldScale();
 RE::hkpWorldRayCastInput input{};input.from=RE::hkVector4(origin.x*scale,origin.y*scale,origin.z*scale,0);input.to=RE::hkVector4(end.x*scale,end.y*scale,end.z*scale,0);input.enableShapeCollectionFilter=true;player->GetCollisionFilterInfo(input.filterInfo);input.filterInfo.SetCollisionLayer(RE::COL_LAYER::kSpell);RE::hkpWorldRayCastOutput hit{};
 {RE::BSReadLockGuard guard(physics->worldLock);world->CastRay(input,hit);}if(!hit.HasHit()||!hit.rootCollidable||ignored(hit.rootCollidable->GetCollisionLayer()))return {};
 alignas(16)float components[4];_mm_storeu_ps(components,hit.normal.quad);RE::NiPoint3 normal{components[0],components[1],components[2]};if(!tttd::placementLimits::slopeAllowed(normal.z))return {};auto center=origin+(end-origin)*hit.hitFraction;if(length(center-player->GetPosition())>6500)return {};
 const auto plan=placementPlan(currentGrowth());const auto placement=adjacentPlacement(cell,center,player,plan.replacing?std::optional<unsigned>(plan.index):std::nullopt);const bool validPoint=placement.has_value();if(placement)center=*placement;center+=normal*3;
 RE::NiPoint3 u{normal.z,0,-normal.x};u=u*(1/length(u));const RE::NiPoint3 v{normal.y*u.z-normal.z*u.y,normal.z*u.x-normal.x*u.z,normal.x*u.y-normal.y*u.x};std::string points="[";
 for(unsigned j=0;j<32;j++){const float angle=j*2*pi/32;auto vertex=center+(u*std::cos(angle)+v*std::sin(angle))*56;float x,y,z;if(!camera->WorldPtToScreenPt3(vertex,x,y,z,1e-5f)||z<=0||x<0||x>1||y<0||y>1)return {};if(j)points+=",";points+=std::format("[{},{}]",x,1-y);}points+="]";
 return std::format("{{\"id\":-1,\"valid\":{},\"points\":{},\"key\":\"{}\"}}",validPoint,points,std::array{'W','S','A','D'}[selectedKind]);
}
