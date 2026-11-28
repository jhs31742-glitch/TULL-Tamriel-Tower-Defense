from pathlib import Path
import sys,json,hashlib,shutil,struct
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (e/'INSTALLED_PRE_HASHES.json').exists():
 (e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()},indent=2));shutil.copytree(r/'Source/Native',e/'NATIVE_BEFORE');shutil.copytree(r/'assets/Data/PrismaUI',e/'UI_BEFORE');shutil.copy2(r/'Source/Tools/export_balance.cpp',e/'BALANCE_EXPORT_BEFORE.cpp')
 profile=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(profile/p):sha(profile/p) for p in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2))
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
for rel in ['meshes/TTTD/CP031/Flame.nif','meshes/TTTD/Weapons/TTTD_Wrench.nif']:
 src=mod/rel;dst=e/'ASSETS_BEFORE'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);n=NifFile(str(src));raw=scope['parse'](src.read_bytes());print(rel,[(i,raw[4][t],len(raw[2][i])) for i,t in enumerate(raw[5]) if 'PSys' in raw[4][t] or 'Float' in raw[4][t]])
 for s in n.shapes:
  print('SHAPE',s.name,'ID',s.id,'SHADER',s.shader.id,'TEXTURES',s.shader.textures)
  if 'Wrench' in rel:print('PROPS',s.shader.properties)
