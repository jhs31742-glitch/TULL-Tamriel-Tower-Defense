from pathlib import Path
import subprocess,sys,json,hashlib,shutil,math
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (e/'INSTALLED_PRE_HASHES.json').exists():
 (e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()},indent=2))
 profiles=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(profiles/k):sha(profiles/k) for k in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2))
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
attack=e/'CANDIDATE/Data/meshes/TTTD/CP035';attack.mkdir(parents=True,exist_ok=True);attackrows=[]
for name in ['Rapid','Ice','Meteor','Flame','Charge']:
 old=r/f'assets/Data/meshes/TTTD/CP035/{name}.nif';regression=subprocess.run([str(e/'AUTHOR_BUILD/Release/audit_tree.exe'),str(old)],capture_output=True,text=True);assert regression.returncode==1 and 'duplicate scene parent' in regression.stdout,(name,regression.stdout)
 backup=e/'ATTACK_BEFORE'/old.name;backup.parent.mkdir(exist_ok=True)
 if not backup.exists():shutil.copy2(old,backup)
 inputs=[r/f'assets/Data/meshes/TTTD/CP034/{name}.nif'] if name!='Charge' else [r/'assets/Data/meshes/TTTD/CP034/ColdCharge.nif',r/'assets/Data/meshes/TTTD/CP034/WarmCharge.nif']
 dst=attack/old.name;subprocess.run([str(e/'AUTHOR_BUILD/Release/author_attack.exe'),str(r/'assets/Data/meshes/TOAM/Arcana/VFX/Arcana_Beam.nif'),str(dst),*[str(p) for p in inputs]],check=True)
 repaired=NifFile(str(dst));broken=NifFile(str(old));assert len(repaired.shapes)==len(broken.shapes)
 for a,b in zip(repaired.shapes,broken.shapes):
  assert (a.verts,a.tris,a.uvs,tuple(a.shader.properties.baseColor),a.shader.properties.baseColorScale)==(b.verts,b.tris,b.uvs,tuple(b.shader.properties.baseColor),b.shader.properties.baseColorScale)
  assert a.parent.name!='Scene Root' and a.parent.name!='BSFadeNode';assert a.parent.parent.name=='AS_CirclePose',(name,a.name,a.parent.name)
 attackrows.append(dict(name=name,oldTree=regression.stdout.strip(),candidateTree='PASS',geometryStyle='IDENTICAL',sha256=sha(dst)))
(e/'ATTACK_VERIFICATION.json').write_text(json.dumps(attackrows,indent=2));print('ATTACK_TREE_REGRESSION_5_FAIL_BEFORE_5_PASS_AFTER')
out=e/'CANDIDATE/Data/meshes/TTTD/Towers';out.mkdir(parents=True,exist_ok=True);reports=[]
for kind in ['Rapid','Heavy','LongRange','Howitzer']:
 src=r/f'assets/Data/meshes/TTTD/Towers/TTTD_{kind}.nif';dst=out/src.name
 backup=e/'ASSETS_BEFORE'/src.name
 if not backup.exists():backup.parent.mkdir(exist_ok=True);shutil.copy2(src,backup)
 subprocess.run([str(e/'AUTHOR_BUILD/Release/author_buff.exe'),str(src),str(r/'assets/Data/meshes/TTTD/CP031/Beam.nif'),str(dst)],check=True)
 old=NifFile(str(src));new=NifFile(str(dst));original={s.name:s for s in old.shapes};added=[]
 for s in new.shapes:
  if s.name in original:
   a=original[s.name];assert s.parent.name==a.parent.name and list(s.verts)==list(a.verts) and list(s.tris)==list(a.tris) and list(s.uvs)==list(a.uvs),(kind,s.name,'original geometry')
   assert s.shader.textures==a.shader.textures,(kind,s.name,'texture');assert bytes(s.shader.properties)==bytes(a.shader.properties) or all(getattr(s.shader.properties,k)==getattr(a.shader.properties,k) for k in ['Shader_Flags_1','Shader_Flags_2','Emissive_Mult','Alpha']),s.name
  else:
   assert s.name.startswith('HTBuffA');assert s.shader_block_name=='BSEffectShaderProperty';assert abs(s.parent.transform.scale-.001)<1e-6
   assert all(math.isfinite(v) for xyz in s.verts for v in xyz);assert s.has_alpha_property;added.append(s.name)
 for name,node in old.nodes.items():
  other=new.nodes[name];assert other.parent.name==node.parent.name if node.parent else other.parent is None
  assert bytes(other.transform)==bytes(node.transform),name
 assert len(new.shapes)==len(old.shapes)+len(added) and len(added)>5
 reports.append(dict(kind=kind,originalShapes=len(old.shapes),added=added,sha256=sha(dst),originalGeometry='IDENTICAL',originalNodeTransforms='IDENTICAL',runtime='USER_TEST_PENDING'))
# Existing HF2 alias must retain the same Rapid appearance.
alias=e/'CANDIDATE/Data/meshes/TTTD/TTTD_HoverTurret.nif';shutil.copy2(out/'TTTD_Rapid.nif',alias)
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(reports,indent=2));print('ASSET_VERIFICATION_PASS',len(reports))
sys.path.insert(0,str(r/'.work/video_deps'))
import imageio_ffmpeg
from PIL import Image,ImageDraw
video=Path('E:/새 폴더/Captures/Skyrim Special Edition 2026-11-27 14-13-34.mp4');reader=imageio_ffmpeg.read_frames(str(video));metadata=next(reader);reader.close();(e/'VIDEO_METADATA.json').write_text(json.dumps(metadata,indent=2))
frames=e/'FRAMES';frames.mkdir(exist_ok=True);subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-i',str(video),'-vf','fps=1/8,scale=480:-1','-q:v','3',str(frames/'%03d.jpg')],check=True)
files=sorted(frames.glob('*.jpg'));sheet=Image.new('RGB',(1920,294*((len(files)+3)//4)),(20,20,20));draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):x=i%4*480;y=i//4*294;sheet.paste(Image.open(p),(x,y+24));draw.text((x+5,y+4),f'{i*8+4}s approx',fill='white')
sheet.save(e/'VIDEO_OVERVIEW.jpg');print('VIDEO_SAMPLED',len(files))
