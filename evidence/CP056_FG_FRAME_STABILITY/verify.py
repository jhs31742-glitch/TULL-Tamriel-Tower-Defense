from pathlib import Path
import json,re,hashlib,sys,shutil
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP056_FG_FRAME_STABILITY';n=r/'Source/Native';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image,ImageChops,ImageStat
atlas=Image.open(r/'assets/Data/textures/TTTD/CP054/FG_FireFlipbook.dds').convert('RGBA');checks=[]
for row in json.loads((e/'FRAME_ASSETS.json').read_text()):
 p=e/'CANDIDATE/Data'/row['path'];assert sha(p)==row['sha256'];im=Image.open(p).convert('RGBA');assert im.size==(256,256);assert int.from_bytes(p.read_bytes()[28:32],'little')==9;j=row['index'];original=atlas.crop(((j%8)*256,(j//8)*256,(j%8+1)*256,(j//8+1)*256));diff=ImageChops.difference(im,original);mean=ImageStat.Stat(diff).mean;assert max(mean)<2,(j,mean);assert im.getchannel('A').getextrema()[0]==0 and im.getchannel('A').getextrema()[1]>100;checks.append(dict(index=j,meanRecompressionError=mean))
assert len(checks)==32 and len({x['sha256'] for x in json.loads((e/'FRAME_ASSETS.json').read_text())})==32
before=(e/'NATIVE_BEFORE/engine_art_vfx.inl').read_text(encoding='utf-8');now=(n/'engine_art_vfx.inl').read_text(encoding='utf-8');trim=lambda s:s.split('bool poseFlameFG(')[1].split('\nbool pose(Lease&')[0];old='\n'.join(x for x in trim(before).splitlines() if 'mat->texCoordScale[0]' not in x);new='\n'.join(x for x in trim(now).splitlines() if 'flameSurface::selectFrame' not in x);assert re.sub(r'\s+','',old)==re.sub(r'\s+','',new)
surface=(n/'flame_surface.inl').read_text(encoding='utf-8');assert 'FG_FireFlipbook.dds' not in surface;assert 'FG_Frame_{:02}.dds' in surface and 'mat->texCoordScale[channel]={1,1}' in surface;assert 'alpha->SetDestBlendMode(RE::NiAlphaProperty::AlphaFunction::kInvSrcAlpha)' in surface;assert 'originalAlpha->CreateDeepCopy(raw)' in surface
changed=[]
for p in (e/'NATIVE_BEFORE').rglob('*'):
 if p.is_file() and p.read_bytes()!=(n/p.relative_to(e/'NATIVE_BEFORE')).read_bytes():assert p.name in {'flame_surface.inl','engine_art_vfx.inl','plugin.cpp','progression_panel.inl','CMakeLists.txt'},p;changed.append(p.name)
for f in ['flame_visual_math.hpp','flame_visual_tests.cpp','charge_surface.inl','hologram_runtime.inl']:assert sha(n/f)==sha(e/'NATIVE_BEFORE'/f)
for build in ['native','native-public']:assert '100% tests passed, 0 tests failed out of 5' in (e/f'TEST_{build}.log').read_text(encoding='utf-8-sig')
report=dict(status='PASS',nativeChanged=changed,frames=checks,FGPose='identical except frame selection call',successfulCP055Creation='preserved engine deep-copy and attach contract',blend='SRC_ALPHA / INV_SRC_ALPHA; no fire additive accumulation',math='unchanged',tests='5/5 each',runtime='NOT_RUN; temporal visual stability pending user game test');(e/'VERIFICATION.json').write_text(json.dumps(report,indent=2));print('32 unique single-frame textures, mip/alpha/crop checks, pose preservation and 5/5 tests PASS')
for j,name in enumerate(['55443fc7-2f36-4baa-8f57-291aadd5f32d','59456a46-10f7-42dc-bb73-8285b902e586','f550f6a3-9da2-430c-8708-f6a5b283cef5']):shutil.copy2(Path('C:/Users/jhs31/AppData/Local/Temp')/f'codex-clipboard-{name}.png',e/f'USER_BEFORE_{j}.png')
