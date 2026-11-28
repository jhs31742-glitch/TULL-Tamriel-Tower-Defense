from pathlib import Path
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP051_ATTACK_PRESENTATION';p=r/'Source/Native/engine_art_vfx.inl';s=p.read_text(encoding='utf-8');s=s.replace('if(!active){leases[24+i].suspended=true;return;}','if(!active){auto& lease=leases[24+i];if(!lease.suspended){lease.suspended=true;lease.tailAge=0;}return;}').replace('leases[24+i].suspended=false;shine','leases[24+i].suspended=false;leases[24+i].tailAge=0;shine');s=s.replace('else if(s.mode==Mode::Flame&&s.refresh<=0)s.suspended=true;','else if(s.mode==Mode::Flame){if(s.refresh<=0&&!s.suspended){s.suspended=true;s.tailAge=0;}if(s.suspended){s.tailAge+=dt;if(s.tailAge>.12f){cancel(s);continue;}}}')
s=s.replace('diameters{6.f,22.f,32.f,40.f}','diameters{14.f,22.f,32.f,40.f}')
needle='mesh->local.rotate.entry[1][2]=.0001f/radii[k];'
assert needle in s;s=s.replace(needle,needle+'''\n   if(k==0&&cam){const auto center=s.position+s.direction*(6.f+15.f*desired.scale);mesh->local.rotate=(desired.rotate.Transpose()*frame(cam->world.translate-center))*mesh->local.rotate;mesh->local.translate=RE::NiPoint3{0,15.f,0}-mesh->local.rotate*RE::NiPoint3{0,256.f,0};}
''')
needle=' float opacity=1.f;';assert needle in s;s=s.replace(needle,''' if(s.mode==Mode::Charge)for(auto& entry:s.chargeSurface.materials)if(entry.geometry->GetGeometryRuntimeData().shaderProperty.get()==entry.replacement.get()){
  auto* material=static_cast<RE::BSEffectShaderProperty*>(entry.replacement.get())->GetMaterial();const bool core=entry.geometry->name==chargeSurface::layers[0];material->baseColorScale=(core?3.4f:1.8f)*(.3f+.7f*std::clamp(s.progress,0.f,1.f));
 }
'''+needle)
s=s.replace('FLAME_STANDALONE_POSE','FLAME_MASTER_ATTACHMENT_POSE');p.write_text(s,encoding='utf-8')
p=r/'Source/Native/charge_surface.inl';s=p.read_text(encoding='utf-8').replace('textures\\\\TTTD\\\\CP048','textures\\\\TTTD\\\\CP051').replace('std::array{.9f,.85f,.7f,.08f}','std::array{.95f,.95f,.8f,.18f}').replace('std::array{1.8f,1.5f,1.4f,1.f}','std::array{3.4f,2.f,1.8f,1.4f}');p.write_text(s,encoding='utf-8')
s=(r/'evidence/CP048_VISIBLE_VFX_REFINEMENT/prepare_assets.py').read_text(encoding='utf-8');start=s.index('# Ring artwork');end=s.index('report=dict(status=',start);s=s[start:end].replace('CP048','CP051').replace("[(110,28),(70,90),(35,220)]","[(410,18),(330,38),(250,90),(155,180),(85,255)]")
s=s.replace("  d.line((512,310,512,714),fill=(255,255,255,200),width=7);d.line((310,512,714,512),fill=(255,255,255,200),width=7)","  im=im.filter(ImageFilter.GaussianBlur(12))")
header="from pathlib import Path\nimport sys,struct,math,io\nr=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data';sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image,ImageDraw,ImageFilter\nscope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']\n"
(e/'prepare_charge.py').write_text(header+s+"\nprint('CHARGE_FOLDED_CORE_GUIDE_TEXTURES_WRITTEN')\n",encoding='utf-8')
for p in [r/'Source/Native/CMakeLists.txt',r/'Source/Native/plugin.cpp',r/'Source/Native/progression_panel.inl',r/'Source/Tools/export_balance.cpp',*[r/'assets/Data/PrismaUI/views/TTTD'/x for x in ['panel.html','panel.js','panel-preview.js','wheel.html']]]:
 s=p.read_text(encoding='utf-8').replace('0.6.16-cp050','0.6.17-cp051').replace('VERSION 0.6.16','VERSION 0.6.17').replace('{0,6,16,0}','{0,6,17,0}');p.write_text(s,encoding='utf-8')
print('CP051_NATIVE_WRITTEN')
