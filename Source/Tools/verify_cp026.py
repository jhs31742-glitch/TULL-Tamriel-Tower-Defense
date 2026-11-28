from pathlib import Path
import sys,json,hashlib,struct,math
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP026_IMPLEMENTATION';data=r/'assets/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
reports=[]
for path in sorted((data/'meshes/TTTD').glob('CP026_*.nif')):
 if 'VanillaFireball' in path.name or 'Transport' in path.name:continue
 n=NifFile(str(path));assert n.game=='SKYRIMSE' and n.rootNode.blockname=='NiNode'
 assert not n.rootNode.controller
 for sh in n.shapes:
  assert sh.verts and sh.tris and all(math.isfinite(x) for v in sh.verts for x in v)
  assert all(0<=i<len(sh.verts) for tri in sh.tris for i in tri)
  assert not sh.controller
  for slot,name in sh.shader.textures.items():
   if name:assert (data/name.replace('\\','/')).exists(),(path,slot,name)
 reports.append({'path':path.relative_to(data).as_posix(),'shapes':len(n.shapes),'sha256':sha(path)})
dds=[]
for path in (data/'textures/TTTD/CP026').glob('*.dds'):
 raw=path.read_bytes();assert raw[:4]==b'DDS ' and raw[84:88]==b'DXT5';h,w=struct.unpack_from('<II',raw,12);mips=struct.unpack_from('<I',raw,28)[0]
 assert mips==int(math.log2(max(w,h)))+1,(path,mips,w,h)
 total=0
 for i in range(mips):total+=max(1,(max(1,w>>i)+3)//4)*max(1,(max(1,h>>i)+3)//4)*16
 assert len(raw)==128+total,(path,len(raw),total)
 dds.append({'path':path.relative_to(data).as_posix(),'mips':mips,'format':'BC3'})
assert sha(data/'meshes/TTTD/CP026_Transport.nif')==sha(e/'DATA_BEFORE/meshes/TTTD/TTTD_Bullet.nif')
assert sha(data/'meshes/TTTD/CP026_VanillaFireballExplosion.nif')==sha(r/'evidence/CP026_NATIVE_VFX/VANILLA_EXPLOSION/meshes/magic/fireballexp01.nif')
for name in ['runtime_policy.hpp','wrench_runtime.inl','wrench_hit_scope.inl','proxy_guard.inl','collision_runtime.hpp','economy_schedule.hpp','progression.hpp']:
 assert sha(r/'Source/Native'/name)==sha(e/'NATIVE_BEFORE'/name),name
result={'nif_assets':reports,'textures':dds,'transport_matches_runtime_loaded_control':True,'vanilla_explosion_byte_identical':True,'SE_AE_policy_unchanged':True,'wrench_immunity_economy_unchanged':True,'runtime':'NOT_RUN'}
(e/'ASSET_VERIFY.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print('PASS',len(reports),'SSE controller-free NiNode assets;',len(dds),'BC3 full mip DDS; original explosion bytes; runtime policy/economy/wrench/proxy guards preserved')
