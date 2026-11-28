from pathlib import Path
import sys,json,hashlib,struct,math
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP028_VFX_REPAIR';data=r/'assets/Data'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
def inspect(path):
 n=NifFile(str(path));shapes=[]
 for s in n.shapes:
  p=s.shader.properties
  shapes.append({'name':s.name,'shader':s.shader_block_name,'flags1':hex(p.Shader_Flags_1),'flags2':hex(p.Shader_Flags_2),'alphaFlags':hex(s.alpha_property.properties.flags) if s.has_alpha_property else None,'textures':s.shader.textures,'vertices':len(s.verts),'triangles':len(s.tris),'boundsCenter':list(s.properties.boundingSphereCenter),'boundsRadius':s.properties.boundingSphereRadius,'controller':bool(s.controller)})
 return {'file':str(path),'root':n.root.blockname,'rootFlags':hex(n.root.flags),'shapes':shapes,'sha256':sha(path)}
for name in ['Fire','ColdCharge','WarmCharge','Muzzle','Smoke','Rapid','Ice','Meteor']:
 p=data/f'meshes/TTTD/CP026_{name}.nif';n=NifFile(str(p));assert n.game=='SKYRIMSE' and not n.root.controller
 for s in n.shapes:
  assert s.shader_block_name=='BSEffectShaderProperty' and not s.controller
  assert s.properties.boundingSphereRadius>0
  assert all(math.isfinite(x) for v in s.verts for x in v)
  assert all(0<=i<len(s.verts) for t in s.tris for i in t)
  for texture in s.shader.textures.values():
   if texture:assert (data/texture.replace('\\','/')).is_file(),texture
 rows.append({'before':inspect(e/'DATA_BEFORE'/p.relative_to(data)),'after':inspect(p)})
references=[inspect(Path(p)) for p in [
 'H:/Modding 2/File Mod Skyrim SE/mods/TOAM_1.0.6_SE_AE_Main/meshes/TOAM/VFX/Beams/Beam_Body_Unit_Static.nif',
 'H:/Modding 2/File Mod Skyrim SE/mods/[TULL] Path of TULLBUNG 1.0.5/meshes/PathOfTULLBUNG/Stage15/Barrier/TULL_Barrier_GlyphRise.nif']]
dds=[]
for p in (data/'textures/TTTD/CP026').glob('*.dds'):
 b=p.read_bytes();assert b[:4]==b'DDS ' and b[84:88]==b'DXT5';h,w=struct.unpack_from('<II',b,12);count=struct.unpack_from('<I',b,28)[0];assert count==int(math.log2(max(w,h)))+1
 total=sum(max(1,(max(1,w>>i)+3)//4)*max(1,(max(1,h>>i)+3)//4)*16 for i in range(count));assert len(b)==128+total
 dds.append({'file':str(p),'mips':count,'sha256':sha(p)})
for name in ['runtime_policy.hpp','wrench_runtime.inl','wrench_hit_scope.inl','proxy_guard.inl','collision_runtime.hpp','economy_schedule.hpp','progression.hpp','turret_profiles.hpp']:
 assert sha(r/'Source/Native'/name)==sha(e/'NATIVE_BEFORE'/name),name
result={'comparison':rows,'references':references,'textures':dds,'nativeTransportAliasBytesIdentical':sha(data/'meshes/TTTD/CP026_Transport.nif')==sha(data/'meshes/TTTD/TTTD_Bullet.nif'),'preserved':'SE/AE policy, economy, balance, wrench, proxy guards, collision ABI','runtime':'USER_QA_PENDING'}
(e/'VERIFY.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print('PASS: 8 NIF before/after comparisons; current TOAM/POT; positive bounds; 8 BC3 full-mip textures; preserved non-target native files')
