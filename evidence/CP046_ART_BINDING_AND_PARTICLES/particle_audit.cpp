#include "NifFile.hpp"
#include "Particles.hpp"
#include "Animation.hpp"
#include <filesystem>
#include <iostream>
using namespace nifly;
int wmain(int n,wchar_t** a){if(n<2)return 1;NifFile f;if(f.Load(std::filesystem::path(a[1])))return 2;auto& h=f.GetHeader();for(unsigned i=0;i<h.GetNumBlocks();++i){
 if(auto* sh=h.GetBlock<BSEffectShaderProperty>(i))std::cout<<i<<" SHADER "<<sh->sourceTexture.get()<<" gray="<<sh->greyscaleTexture.get()<<" gain="<<sh->baseColorScale<<" color="<<sh->baseColor.r<<","<<sh->baseColor.g<<","<<sh->baseColor.b<<","<<sh->baseColor.a<<char(10); if(auto* v=h.GetBlock<NiPSysEmitter>(i))std::cout<<i<<" EMITTER "<<v->name.get()<<" speed="<<v->speed<<" var="<<v->speedVariation<<" decl="<<v->declination<<" planar="<<v->planarAngle<<" life="<<v->lifeSpan<<" radius="<<v->radius<<'\n';
 if(auto* v=h.GetBlock<NiPSysVolumeEmitter>(i))std::cout<<i<<" emitterNode="<<v->emitterNodeRef.index<<'\n';
 if(auto* v=h.GetBlock<NiParticleSystem>(i))std::cout<<i<<" PARTICLES "<<v->name.get()<<" world="<<v->isWorldSpace<<'\n';
 if(auto* v=h.GetBlock<NiNode>(i)){std::cout<<i<<" NODE "<<v->name.get()<<" pos="<<v->transform.translation.x<<","<<v->transform.translation.y<<","<<v->transform.translation.z<<" rot=";for(int k=0;k<3;++k){auto row=v->transform.rotation[k];std::cout<<row.x<<","<<row.y<<","<<row.z<<";";}std::cout<<'\n';}
 }return 0;}
