#include "NifFile.hpp"
#include "Particles.hpp"
#include "Animation.hpp"
#include <filesystem>
#include <iostream>
using namespace nifly;
int wmain(int n,wchar_t** a){if(n<2)return 1;NifFile f;if(f.Load(std::filesystem::path(a[1])))return 2;auto& h=f.GetHeader();for(unsigned i=0;i<h.GetNumBlocks();++i){auto* block=h.GetBlock<NiObject>(i);std::cout<<i<<" "<<block->GetBlockName();
if(auto* v=dynamic_cast<NiTimeController*>(block))std::cout<<" flags="<<v->flags<<" time="<<v->startTime<<","<<v->stopTime<<" freq="<<v->frequency<<" phase="<<v->phase<<" target="<<v->targetRef.index<<" next="<<v->nextControllerRef.index;
if(auto* v=dynamic_cast<NiPSysEmitter*>(block))std::cout<<" speed="<<v->speed<<" variation="<<v->speedVariation<<" decl="<<v->declination<<","<<v->declinationVariation<<" angle="<<v->planarAngle<<","<<v->planarAngleVariation<<" radius="<<v->radius<<","<<v->radiusVariation<<" life="<<v->lifeSpan<<","<<v->lifeSpanVariation;
if(auto* v=dynamic_cast<NiPSysCylinderEmitter*>(block))std::cout<<" cylinder="<<v->radius<<","<<v->height;
if(auto* v=dynamic_cast<NiFloatInterpolator*>(block))std::cout<<" value="<<v->floatValue<<" data="<<v->dataRef.index;
if(auto* v=dynamic_cast<NiBoolInterpolator*>(block))std::cout<<" value="<<int(v->boolValue)<<" data="<<v->dataRef.index;
if(auto* v=dynamic_cast<NiPSysEmitterCtlr*>(block))std::cout<<" visibility="<<v->visInterpolatorRef.index;
std::cout<<'\n';}return 0;}
