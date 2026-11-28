from pathlib import Path
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP048_VISIBLE_VFX_REFINEMENT';p=r/'Source/Native'
original=(e/'NATIVE_BEFORE/blueprint_surface.inl').read_text(encoding='utf-8');s=original.replace('namespace blueprintSurface {','namespace chargeSurface {').replace('std::array<std::array<RE::NiPointer<RE::NiSourceTexture>,4>,4> textures;','std::array<RE::NiPointer<RE::NiSourceTexture>,4> textures;')
start=s.index('bool textureSet(unsigned kind)');end=s.index('bool prepare(',start)
s=s[:start]+'''bool textureSet(unsigned){
 for(unsigned k=0;k<4;++k)if(!textures[k]){const auto path=std::format("textures\\\\TTTD\\\\CP048\\\\Charge_{}_Folded.dds",k);RE::NiPointer<RE::NiTexture> loaded;RE::BSShaderManager::GetTexture(path.c_str(),true,loaded,false);if(!loaded||!loaded->GetRTTI()||std::strcmp(loaded->GetRTTI()->GetName(),"NiSourceTexture")){SKSE::log::error("CHARGE_TEXTURE_REJECT path={}",path);return false;}textures[k].reset(static_cast<RE::NiSourceTexture*>(loaded.get()));}return true;
}
'''+s[end:]
s=s.replace('kind>=4','kind>=2').replace('HOLO_','CHARGE_').replace('textures[kind][k]','textures[k]')
s=s.replace('!artMaterials::collect(copy.get(),plan,{.4f,.88f,1.f},1.f)','!artMaterials::collect(copy.get(),plan,{1.f,1.f,1.f},1.f)')
s=s.replace('m->baseColor.red=.4f;m->baseColor.green=.88f;m->baseColor.blue=1;m->baseColor.alpha=std::array{.83f,.16f,.4f,.17f}[k];m->baseColorScale=std::array{1.3f,1.1f,1.2f,1.4f}[k];m->softFalloffDepth=0;', 'const RE::NiColor color=kind?RE::NiColor{.24f,.72f,1.f}:RE::NiColor{1.f,.52f,.09f};m->baseColor=color;m->baseColor.alpha=std::array{.9f,.85f,.7f,.08f}[k];m->baseColorScale=std::array{1.8f,1.5f,1.4f,1.f}[k];m->softFalloffDepth=0;')
s=s.replace('// TOAM\'s private-branch/property/material pattern. The resource is the exact\n// known Beam path; blueprint UV projection is baked into private textures.', '// Private charge layers use the proven Beam resource and immutable geometry.\n// The approved core/two guide rings/outer glow are baked into folded textures.')
# Explicit RGB assignment avoids NiColorA conversion assumptions.
s=s.replace('m->baseColor=color;','m->baseColor.red=color.red;m->baseColor.green=color.green;m->baseColor.blue=color.blue;')
(p/'charge_surface.inl').write_text(s,encoding='utf-8')
f=p/'plugin.cpp';s=f.read_text(encoding='utf-8');s=s.replace('#include "art_materials.inl"','#include "art_materials.inl"\n#include "charge_surface.inl"');assert s!=f.read_text(encoding='utf-8');f.write_text(s,encoding='utf-8')
f=p/'engine_art_vfx.inl';s=f.read_text(encoding='utf-8');s=s.replace('artMaterials::State materials;','artMaterials::State materials;chargeSurface::State chargeSurface;')
old='if(!active){cancel(leases[24+i]);return;}request(24+i,slot.turret,Mode::Flame,point,direction,range);shine'
new='if(!active){leases[24+i].suspended=true;return;}request(24+i,slot.turret,Mode::Flame,point,direction,range);leases[24+i].suspended=false;shine'
assert old in s;s=s.replace(old,new)
old='auto* root=s.effect?s.effect->Get3D():nullptr;if(!root)return false;RE::NiUpdateData update{};'
new='auto* root=s.effect?s.effect->Get3D():nullptr;if(!root)return false;if(s.mode==Mode::Charge&&!chargeSurface::prepare(s.chargeSurface,s.effect.get(),s.cold?1u:0u)){alpha(root,0);return false;}RE::NiUpdateData update{};'
assert old in s;s=s.replace(old,new)
start=s.index('  // Authored rings/core use real game units.');end=s.index('\n else if(s.mode==Mode::Flame)',start)
s=s[:start]+'''  // Core, two independent guide planes, and a restrained glow. Keep the exact
  // successful Beam path and GPU buffers; only private instance transforms/materials change.
  desired.translate=s.position+s.direction*6.f;desired.scale=.8f+.2f*std::clamp(s.progress,0.f,1.f);
 }'''+s[end:]
needle='axis->local=*local;\n float opacity=1.f;'
replacement='''axis->local=*local;
 if(s.mode==Mode::Charge){
  constexpr std::array radii{.416f,1.04f,1.6f,1.92f},diameters{6.f,22.f,32.f,40.f};
  const float progress=std::clamp(s.progress,0.f,1.f);
  for(unsigned k=0;k<4;++k)if(auto* mesh=node(s,chargeSurface::layers[k])){
   const float angle=k==1?progress*.6f:k==2?-progress*.4f:0.f,c=std::cos(angle),sn=std::sin(angle),diam=diameters[k];
   mesh->local.scale=1.f;mesh->local.translate={diam*.5f*sn,std::array{15.f,5.f+4.f*(1-progress),-2.f+4.f*(1-progress),7.f}[k],-diam*.5f*c};
   for(auto& row:mesh->local.rotate.entry)for(auto& v:row)v=0;
   mesh->local.rotate.entry[0][0]=diam/(2*radii[k])*c;mesh->local.rotate.entry[2][0]=diam/(2*radii[k])*sn;
   mesh->local.rotate.entry[0][1]=-diam/512.f*sn;mesh->local.rotate.entry[2][1]=diam/512.f*c;mesh->local.rotate.entry[1][2]=.0001f/radii[k];
  }
 }
 float opacity=1.f;'''
assert needle in s;s=s.replace(needle,replacement)
s=s.replace('if(s.mode==Mode::Charge&&s.suspended)','if((s.mode==Mode::Charge||s.mode==Mode::Flame)&&s.suspended)')
s=s.replace('if(s.mode!=Mode::Flame)artMaterials::apply','if(s.mode!=Mode::Flame&&s.mode!=Mode::Charge)artMaterials::apply')
old='else if((s.mode==Mode::Aura||s.mode==Mode::Flame)&&s.refresh<=0){cancel(s);continue;}'
new='else if(s.mode==Mode::Flame&&s.refresh<=0)s.suspended=true;else if(s.mode==Mode::Aura&&s.refresh<=0){cancel(s);continue;}'
assert old in s;s=s.replace(old,new)
# First-pose diagnostics report the independent emitter contract for this candidate.
s=s.replace('if(s.mode==Mode::Charge)SKSE::log::info','if(s.mode==Mode::Flame)SKSE::log::info("FLAME_STANDALONE_POSE slot={} span={} owner={:08X} persistentLease=true",i,s.span,s.owner.get()?s.owner.get()->GetFormID():0);if(s.mode==Mode::Charge)SKSE::log::info')
f.write_text(s,encoding='utf-8')
print('NATIVE_CHARGE_PRIVATE_PLANES_AND_PERSISTENT_FLAME_WRITTEN')
