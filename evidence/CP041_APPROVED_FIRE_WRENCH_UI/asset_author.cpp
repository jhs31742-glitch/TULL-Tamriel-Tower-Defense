#include "NifFile.hpp"
#include "Particles.hpp"
#include "Animation.hpp"
#include <filesystem>
#include <iostream>
#include <string>
using namespace nifly;
int wmain(int argc,wchar_t** argv){if(argc<2)return 1;NifFile f;if(f.Load(std::filesystem::path(argv[1])))return 2;auto& h=f.GetHeader();
 if(argc==4){const std::wstring mode=argv[3];
  if(mode==L"wrench"){
   unsigned changed=0;for(auto* shape:f.GetShapes())if(shape->name.get().find("Gold")!=std::string::npos||shape->name.get().find("Rune")!=std::string::npos||shape->name.get().find("Crystal")!=std::string::npos){
    auto* shader=dynamic_cast<BSLightingShaderProperty*>(f.GetShader(shape));if(!shader)return 3;shader->SetShaderType(2);shader->shaderFlags1|=SLSF1_OWN_EMIT;shader->shaderFlags2|=SLSF2_GLOW_MAP;shader->emissiveColor=Vector3(1.f,.58f,.075f);shader->emissiveMultiple=1.5f;
    auto* tex=h.GetBlock<BSShaderTextureSet>(shader->textureSetRef);if(!tex||tex->textures.size()<3)return 4;tex->textures[2].get()="textures\\TTTD\\CP041\\WrenchLineGlow.dds";++changed;
   }if(changed!=4)return 5;
  }else if(mode==L"flame"){
   auto* emitter=h.GetBlock<NiPSysCylinderEmitter>(102);auto* particles=h.GetBlock<NiParticleSystem>(97);auto* scale=h.GetBlock<BSPSysScaleModifier>(106);auto* color=h.GetBlock<BSPSysSimpleColorModifier>(104);if(!emitter||!particles||!scale||!color||scale->floats.size()!=6)return 6;
   particles->isWorldSpace=false;emitter->speed=1110;emitter->speedVariation=10;emitter->declinationVariation=.17f;emitter->planarAngleVariation=6.28318530718f;emitter->NiPSysEmitter::radius=52;emitter->radiusVariation=6;emitter->lifeSpan=.35f;emitter->lifeSpanVariation=.04f;emitter->radius=.5f;emitter->height=2;
   const float sizes[6]{.10f,.32f,.57f,.80f,.95f,1.f};for(unsigned i=0;i<6;++i)scale->floats[i]=sizes[i];
   color->fadeInPercent=.025f;color->fadeOutPercent=.3f;color->color1=Color4(.4f,.4f,.4f,0);color->color2=Color4(.55f,.55f,.55f,.85f);color->color3=Color4(.08f,.08f,.08f,0);
   for(unsigned id:{15u,45u,67u,25u,47u,69u}){auto* data=h.GetBlock<NiFloatData>(id);if(!data)return 7;for(unsigned k=0;k<data->data.GetNumKeys();++k){auto key=data->data.GetKey(k);key.value=id==15||id==45||id==67?.35f:1110.f;key.forward=key.backward=0;data->data.SetKey(k,key);}}
   for(unsigned id:{26u,48u,70u}){auto* interp=h.GetBlock<NiFloatInterpolator>(id);if(!interp)return 8;interp->floatValue=180;}
  }else return 9;
  NifSaveOptions options;options.optimize=false;options.sortBlocks=false;if(f.Save(std::filesystem::path(argv[2]),options))return 10;std::cout<<"EXISTING_BLOCKS_ONLY_SAVED\n";return 0;
 }
 for(unsigned i=0;i<h.GetNumBlocks();++i){
  if(auto* x=h.GetBlock<NiPSysCylinderEmitter>(i))std::cout<<i<<" EMITTER speed="<<x->speed<<" variation="<<x->speedVariation<<" declination="<<x->declination<<" variation="<<x->declinationVariation<<" planar="<<x->planarAngle<<" var="<<x->planarAngleVariation<<" particleRadius="<<x->NiPSysEmitter::radius<<" rVar="<<x->radiusVariation<<" life="<<x->lifeSpan<<" lifeVar="<<x->lifeSpanVariation<<" cylinder="<<x->radius<<","<<x->height<<" node="<<x->emitterNodeRef.index<<'\n';
  if(auto* x=h.GetBlock<NiFloatInterpolator>(i))std::cout<<i<<" FLOAT "<<x->floatValue<<" data="<<x->dataRef.index<<'\n';
  if(auto* x=h.GetBlock<NiFloatData>(i)){std::cout<<i<<" KEYS";for(unsigned j=0;j<x->data.GetNumKeys();++j){auto k=x->data.GetKey(j);std::cout<<" "<<k.time<<":"<<k.value;}std::cout<<'\n';}
  if(auto* x=h.GetBlock<NiPSysData>(i))std::cout<<i<<" CAPACITY "<<x->GetNumVertices()<<" infos="<<x->particleInfo.size()<<" active="<<x->numActive<<'\n';
  if(auto* x=h.GetBlock<BSPSysSimpleColorModifier>(i))std::cout<<i<<" COLOR "<<x->color1.r<<","<<x->color1.g<<","<<x->color1.b<<","<<x->color1.a<<" / "<<x->color2.r<<","<<x->color2.g<<","<<x->color2.b<<","<<x->color2.a<<" / "<<x->color3.r<<","<<x->color3.g<<","<<x->color3.b<<","<<x->color3.a<<" fade="<<x->fadeInPercent<<","<<x->fadeOutPercent<<'\n';
  if(auto* x=h.GetBlock<BSPSysScaleModifier>(i)){std::cout<<i<<" SCALE";for(auto v:x->floats)std::cout<<" "<<v;std::cout<<'\n';}
  if(auto* x=h.GetBlock<NiParticleSystem>(i))std::cout<<i<<" PARTICLES world="<<x->isWorldSpace<<" data="<<x->psysDataRef.index<<'\n';
  if(auto* x=h.GetBlock<NiNode>(i))std::cout<<i<<" NODE "<<x->name.get()<<" pos="<<x->transform.translation.x<<","<<x->transform.translation.y<<","<<x->transform.translation.z<<" scale="<<x->transform.scale<<'\n';
 }
 return 0;
}
