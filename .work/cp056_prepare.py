from pathlib import Path
import json,shutil,hashlib,sys,struct,io
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP056_FG_FRAME_STABILITY';e.mkdir(exist_ok=True);m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not (e/'INSTALLED_PRE_HASHES.json').exists();(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()},indent=2));pr=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(pr/n):sha(pr/n) for n in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2));shutil.copytree(r/'Source/Native',e/'NATIVE_BEFORE');shutil.copy2(Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log'),e/'CP055_OUTPUT_RUNTIME.log')
sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image
im=Image.open(r/'assets/Data/textures/TTTD/CP054/FG_FireFlipbook.dds').convert('RGBA');report=[]
for j in range(32):
 frame=im.crop(((j%8)*256,(j//8)*256,(j%8+1)*256,(j//8+1)*256));frame.save(e/f'FRAME_{j:02}.png');chunks=[];first=None;count=0
 while True:
  stream=io.BytesIO();frame.save(stream,format='DDS',pixel_format='DXT5');raw=stream.getvalue();first=first or raw[:128];chunks.append(raw[128:]);count+=1
  if frame.size==(1,1):break
  frame=frame.resize((max(1,frame.width//2),max(1,frame.height//2)),Image.Resampling.LANCZOS)
 h=bytearray(first);struct.pack_into('<I',h,8,struct.unpack_from('<I',h,8)[0]|0x20000);struct.pack_into('<I',h,28,count);struct.pack_into('<I',h,108,0x401008);p=e/f'CANDIDATE/Data/textures/TTTD/CP056/FG_Frame_{j:02}.dds';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(h)+b''.join(chunks));report.append(dict(index=j,path=p.relative_to(e/'CANDIDATE/Data').as_posix(),sha256=sha(p),mips=count))
(e/'FRAME_ASSETS.json').write_text(json.dumps(report,indent=2));print('32 standalone frames with full mip chains prepared')
p=r/'Source/Native/flame_surface.inl';s=p.read_text(encoding='utf-8');s=s.replace('RE::NiPointer<RE::BSShaderProperty> property;','RE::NiPointer<RE::BSShaderProperty> property;unsigned frame{};').replace('bool rejected{},sampled{};','bool rejected{},sampled{},frameRejectLogged{};').replace('RE::NiPointer<RE::NiSourceTexture> fire,haze;','std::array<RE::NiPointer<RE::NiSourceTexture>,32> fireFrames;RE::NiPointer<RE::NiSourceTexture> haze;')
old=' if(!texture(fire,"textures\\\\TTTD\\\\CP054\\\\FG_FireFlipbook.dds")||!texture(haze,"textures\\\\TTTD\\\\CP038\\\\vaportile01.dds"))return reject("texture");'
new=' for(unsigned frame=0;frame<fireFrames.size();++frame){const auto path=std::format("textures\\\\TTTD\\\\CP056\\\\FG_Frame_{:02}.dds",frame);if(!texture(fireFrames[frame],path.c_str()))return reject("frame_texture");}\n if(!texture(haze,"textures\\\\TTTD\\\\CP038\\\\vaportile01.dds"))return reject("haze_texture");';assert old in s;s=s.replace(old,new)
s=s.replace('alpha->SetDestBlendMode(k?RE::NiAlphaProperty::AlphaFunction::kInvSrcAlpha:RE::NiAlphaProperty::AlphaFunction::kOne);','alpha->SetDestBlendMode(RE::NiAlphaProperty::AlphaFunction::kInvSrcAlpha);').replace('fire=SRC_ALPHA_ONE haze=SRC_ALPHA_INV_SRC_ALPHA','fire=SRC_ALPHA_INV_SRC_ALPHA haze=SRC_ALPHA_INV_SRC_ALPHA')
s=s.replace('mat->sourceTexture=smoke?haze:fire;','mat->sourceTexture=smoke?haze:fireFrames[0];');needle='  mat->greyscaleTexture.reset();mat->greyscaleTexturePath="";';s=s.replace(needle,needle+'\n  for(unsigned channel=0;channel<2;++channel){mat->texCoordScale[channel]={1,1};mat->texCoordOffset[channel]={0,0};}')
s=s.replace('state.rejected=false;SKSE::log::info','state.rejected=false;SKSE::log::info("FG_FRAME_READY sources=32 standaloneFrames=true identityUV=true blend=STANDARD_ALPHA");SKSE::log::info')
s=s.rstrip();assert s.endswith('}');s=s[:-1]+'''bool selectFrame(State& state,Card& card,unsigned index){
 if(index>=fireFrames.size())return false;if(index==card.frame)return true;
 auto* prop=static_cast<RE::BSEffectShaderProperty*>(card.property.get());auto* mat=prop->GetMaterial();mat->sourceTexture=fireFrames[index];mat->sourceTexturePath=mat->sourceTexture->name;
 // Rebuild the geometry binding only when its texture changes. No animated UVs.
 if(!prop->SetupGeometry(card.geometry.get())){if(!state.frameRejectLogged){state.frameRejectLogged=true;SKSE::log::warn("FG_FRAME_BIND_REJECT frame={} pixels=UNVERIFIED",index);}return false;}
 card.frame=index;return true;
}
}
''';p.write_text(s,encoding='utf-8')
p=r/'Source/Native/engine_art_vfx.inl';s=p.read_text(encoding='utf-8');old='  if(i<tttd::flameVisual::fireCount){mat->texCoordScale[0]={.125f-1.f/2048,.25f-1.f/1024};mat->texCoordOffset[0]={float(sample.frame%8)*.125f+.5f/2048,float(sample.frame/8)*.25f+.5f/1024};}';new='  if(i<tttd::flameVisual::fireCount&&!flameSurface::selectFrame(s.flameSurface,card,sample.frame))alpha(mesh,0);';assert old in s;s=s.replace(old,new);p.write_text(s,encoding='utf-8')
for p in [r/'Source/Native/CMakeLists.txt',r/'Source/Native/plugin.cpp',r/'Source/Native/progression_panel.inl']:
 s=p.read_text(encoding='utf-8').replace('0.6.21','0.6.22').replace('cp055','cp056').replace('{0,6,21,0}','{0,6,22,0}');p.write_text(s,encoding='utf-8')
