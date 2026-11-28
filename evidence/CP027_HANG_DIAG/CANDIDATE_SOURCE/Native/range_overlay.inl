// Presentation only: use the same upgraded profile as targeting. No physics or damage writes.
std::string rangeOverlay(RE::NiCamera* cam,const tttd::growth::State& progress){
 if(!panelSettings.rangeDisplay||!cam||wheelBlockedContext())return {};
 std::string rings;auto ring=[&](RE::NiPoint3 center,float radius,bool minimum){
  std::string lines;std::optional<std::array<float,2>> previous;
  for(unsigned j=0;j<=128;++j){const float angle=j*2*pi/128;const RE::NiPoint3 point=center+RE::NiPoint3{radius*std::cos(angle),radius*std::sin(angle),3};float x{},y{},z{};
   const bool projected=cam->WorldPtToScreenPt3(point,x,y,z,1e-5f);
   if(!projected||z<=0||!std::isfinite(x)||!std::isfinite(y)||std::abs(x)>10000||std::abs(y)>10000){previous.reset();continue;}
   const std::array<float,2> current{x,1-y};
   if(previous){auto a=*previous,b=current;if(tttd::clipRangeLine(a,b)){if(!lines.empty())lines+=",";lines+=std::format("[{},{},{},{}]",a[0],a[1],b[0],b[1]);}}
   previous=current;
  }
  if(lines.empty())return;if(!rings.empty())rings+=",";rings+=std::format("{{\"minimum\":{},\"lines\":[{}]}}",minimum,lines);
 };
 for(const auto& slot:slots){auto ref=slot.turret.get();if(!ref||slot.left<=0||ref->IsDisabled()||!ref->Get3D())continue;
  auto profile=tttd::growth::profile(progress,slot.kind);ring(ref->GetPosition(),profile.range,false);
  if(slot.kind==tttd::TurretKind::Howitzer)ring(ref->GetPosition(),tttd::mortarMinimumRange,true);
 }
 return rings.empty()?std::string{}:std::format("{{\"id\":-2,\"rings\":[{}]}}",rings);
}
