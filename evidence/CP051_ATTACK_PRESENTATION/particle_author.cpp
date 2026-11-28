#include "NifFile.hpp"
#include "Particles.hpp"
#include "Animation.hpp"
#include <filesystem>
#include <iostream>
using namespace nifly;
int wmain(int n,wchar_t** a){if(n!=5)return 1;NifFile f;if(f.Load(std::filesystem::path(a[1])))return 2;auto& h=f.GetHeader();const bool flame=std::wstring(a[3])==L"flame";auto* root=h.GetBlock<BSMasterParticleSystem>(0u);auto* node=h.GetBlock<NiNode>(1);auto* data=h.GetBlock<NiPSysData>(5);auto* ps=h.GetBlock<NiParticleSystem>(6);auto* emitter=h.GetBlock<NiPSysCylinderEmitter>(16);auto* shader=h.GetBlock<BSEffectShaderProperty>(12);auto* rate=h.GetBlock<NiFloatInterpolator>(9);auto* enabled=h.GetBlock<NiBoolInterpolator>(10);auto* scale=h.GetBlock<BSPSysScaleModifier>(21);auto* color=h.GetBlock<BSPSysSimpleColorModifier>(18);if(!root||!node||!data||!ps||!emitter||!shader||!rate||!enabled||!scale||!color)return 3;
std::cout<<"sourcePool="<<data->GetNumVertices()<<" infos="<<data->particleInfo.size()<<" rootSystems="<<root->particleSysRefs.GetSize()<<'\n';
root->particleSysRefs.SetIndices({6});std::vector<uint32_t> children;node->childRefs.GetIndices(children);std::erase(children,24u);node->childRefs.SetIndices(children);
// Use one real master-particle branch. Remove its independent oversized glow branch.
h.GetBlock<NiPSysAgeDeathModifier>(14)->spawnOnDeath=false;auto* spawned=h.GetBlock<NiPSysSpawnModifier>(17);spawned->isActive=false;spawned->numSpawnGenerations=0;spawned->percentSpawned=0;
emitter->isActive=true;emitter->speed=flame?1110.f:0.f;emitter->speedVariation=flame?10.f:0.f;emitter->lifeSpan=flame?.35f:.12f;emitter->lifeSpanVariation=flame?.04f:.02f;emitter->NiPSysEmitter::radius=flame?52.f:12.f;emitter->radiusVariation=flame?6.f:2.f;emitter->declination=0;emitter->declinationVariation=flame?.17f:0;emitter->planarAngleVariation=6.28318530718f;emitter->radius=.5f;emitter->height=flame?2.f:1.f;rate->floatValue=flame?100.f:80.f;enabled->boolValue=1;enabled->dataRef.index=NIF_NPOS;ps->isWorldSpace=true;
auto* ctl=h.GetBlock<BSPSysMultiTargetEmitterCtlr>(7);ctl->phase=0;ctl->flags=72;
if(flame&&data->GetNumVertices()<128){NifFile donor;if(donor.Load(std::filesystem::path(a[4])))return 4;*data=*donor.GetHeader().GetBlock<NiPSysData>(96);}
scale->floats.resize(6);const float cone[6]{.1f,.32f,.57f,.8f,.95f,1.f},tail[6]{.7f,.9f,1.f,.85f,.5f,0.f};for(unsigned i=0;i<6;++i)scale->floats[i]=flame?cone[i]:tail[i];
color->fadeInPercent=flame?.025f:0.f;color->fadeOutPercent=flame?.3f:.75f;color->color1=Color4(1,1,1,0);color->color2=Color4(1,1,1,flame?.9f:.8f);color->color3=Color4(.25f,.25f,.25f,0);
NifFile donor;if(donor.Load(std::filesystem::path(a[4])))return 4;auto* ds=donor.GetHeader().GetBlock<BSEffectShaderProperty>(98);auto* da=donor.GetHeader().GetBlock<NiAlphaProperty>(99);auto* alpha=h.GetBlock<NiAlphaProperty>(13);if(!ds||!da||!alpha)return 5;shader->shaderFlags1=(ds->shaderFlags1|SLSF1_GREYSCALETOPALETTE_COLOR|SLSF1_GREYSCALETOPALETTE_ALPHA)&~SLSF1_SOFT_EFFECT;shader->shaderFlags2=ds->shaderFlags2;shader->softFalloffDepth=0;alpha->flags=da->flags;alpha->threshold=da->threshold;data->subtexOffsets=donor.GetHeader().GetBlock<NiPSysData>(96)->subtexOffsets;
shader->sourceTexture.get()="textures\\TTTD\\CP051\\FireFlipbook.dds";shader->greyscaleTexture.get()="textures\\TTTD\\CP051\\FireGradient.dds";shader->baseColor=Color4(1,1,1,1);shader->baseColorScale=flame?2.6f:1.8f;
std::cout<<"targetPool="<<data->GetNumVertices()<<" emitterSpeed="<<emitter->speed<<" life="<<emitter->lifeSpan<<" rate="<<rate->floatValue<<" world="<<ps->isWorldSpace<<'\n';NifSaveOptions o;o.optimize=false;o.sortBlocks=false;return f.Save(std::filesystem::path(a[2]),o);}

