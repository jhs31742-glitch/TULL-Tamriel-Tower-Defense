from pathlib import Path
r=Path('G:/SkyrimDev/TTTD');p=r/'Source/Native/plugin.cpp';s=p.read_text(encoding='utf-8');s=s.replace('#include "engine_art_vfx.inl"','#include "flame_visual_math.hpp"\n#include "flame_surface.inl"\n#include "engine_art_vfx.inl"');p.write_text(s,encoding='utf-8')
p=r/'Source/Native/engine_art_vfx.inl';s=p.read_text(encoding='utf-8').replace('chargeSurface::State chargeSurface;','chargeSurface::State chargeSurface;flameSurface::State flameSurface;')
a=s.index('// CP053: restore');b=s.index('bool pose(Lease&',a)
helper='''// F-G: individually animated fire patches expand in a cone. The visible
// source mesh/GPU data is reused; no dependence on the non-emitting NiPSys.
bool poseFlameFG(Lease& s,RE::NiCamera* cam){
 auto* root=s.effect?s.effect->Get3D():nullptr;if(!root||!flameSurface::prepare(s.flameSurface,s.effect.get()))return false;
 RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);
 auto* axis=node(s,"AS_BeamAxis");if(!axis||!axis->parent)return false;
 RE::NiTransform desired;desired.translate=s.position;desired.rotate=frame(s.direction);desired.scale=1;
 auto local=tttd::artLocalPose(axis->parent->world,desired);if(!local)return false;axis->local=*local;
 alpha(root,1);alpha(node(s,"BrightGlowMesh01"),0);root->Update(update);
 for(unsigned i=0;i<s.flameSurface.cards.size();++i){
  const auto sample=tttd::flameVisual::sample(i,s.visibleAge,s.span);auto& card=s.flameSurface.cards[i];auto* mesh=card.geometry.get();
  const auto center=s.position+desired.rotate*RE::NiPoint3{sample.x,sample.y,sample.z};
  const auto normal=unit(cam?cam->world.translate-center:RE::NiPoint3{0,-1,0});const auto right=unit(cross(s.direction,normal),{1,0,0}),up=unit(cross(normal,right),{0,0,1});
  const float c=std::cos(sample.roll),sn=std::sin(sample.roll);const auto x=(right*c+up*sn)*(sample.width/52.746422f),y=(up*c-right*sn)*(sample.height/45.135578f);
  RE::NiTransform sprite;sprite.scale=1;for(unsigned row=0;row<3;++row){sprite.rotate.entry[row][0]=std::array{x.x,x.y,x.z}[row];sprite.rotate.entry[row][1]=std::array{y.x,y.y,y.z}[row];sprite.rotate.entry[row][2]=std::array{normal.x,normal.y,normal.z}[row]*.01f;}
  sprite.translate=center-sprite.rotate*RE::NiPoint3{0,0,-.7872294f};auto pose=tttd::artLocalPose(s.flameSurface.holder->world,sprite);
  if(!pose){alpha(mesh,0);continue;}mesh->local=*pose;alpha(mesh,sample.opacity);
  auto* mat=static_cast<RE::BSEffectShaderProperty*>(card.property.get())->GetMaterial();mat->baseColor.alpha=sample.opacity;
  if(i<tttd::flameVisual::fireCount){mat->texCoordScale[0]={.125f-1.f/2048,.25f-1.f/1024};mat->texCoordOffset[0]={float(sample.frame%8)*.125f+.5f/2048,float(sample.frame/8)*.25f+.5f/1024};}
 }
 root->Update(update);root->UpdateWorldBound();return true;
}
'''
s=s[:a]+helper+s[b:];s=s.replace('return poseFlameCP038(s);','return poseFlameFG(s,cam);').replace('FLAME_CP038_RESTORED_POSE','FLAME_FG_SPRITES_POSE').replace('baseline=CP038 externalADDN=5,34 cylinder09=VISIBLE','style=FG fire=40 haze=8 cylinder09=DETACHED');p.write_text(s,encoding='utf-8')
for p in [r/'Source/Native/CMakeLists.txt',r/'Source/Native/plugin.cpp',r/'Source/Native/progression_panel.inl']:
 s=p.read_text(encoding='utf-8').replace('0.6.19','0.6.20').replace('cp053','cp054').replace('{0,6,19,0}','{0,6,20,0}');p.write_text(s,encoding='utf-8')
