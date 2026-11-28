from pathlib import Path
import json,hashlib,struct,sys,subprocess
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP057_FLAME_SAFETY';n=r/'Source/Native';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
old=parse((e/'FLAME_BEFORE.nif').read_bytes());new=parse((e/'CANDIDATE/Data/meshes/TTTD/CP031/Flame.nif').read_bytes());b=new[2]
assert new[3:]==old[3:];changed=[i for i in range(len(b)) if old[2][i]!=b[i]];assert changed==[0,1]
assert struct.unpack_from('<Iii',b[0],4)==(1,1,-1);assert struct.unpack_from('<I',b[1],4)[0]==0
assert b[0][16:]==old[2][0][20:]
# Follow the actual visual child graph, not the serialized orphan block inventory.
active=[]
def walk(i):
 active.append(i);block=b[i];kind=new[4][new[5][i]]
 if kind in ['BSFadeNode','NiNode','NiBillboardNode']:
  count=struct.unpack_from('<I',block,4)[0];assert struct.unpack_from('<i',block,8+4*count)[0]==-1
  at=72+4*count;children=struct.unpack_from('<I',block,at)[0]
  for j in range(children):walk(struct.unpack_from('<I',block,at+4+4*j)[0])
walk(0);assert set(active)=={0,115,80,81}
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
f=NifFile(str(e/'CANDIDATE/Data/meshes/TTTD/CP031/Flame.nif'))
assert f.rootNode.properties.controllerID==0xffffffff
extras=[(x.blockname,x.name) for x in f.rootNode.extra_data()];assert extras==[('BSXFlags','BSX')]
for v in f.nodes.values():
 if v.id in (0,80,115):assert v.properties.controllerID==0xffffffff
shape=next(s for s in f.shapes if s.name=='BrightGlowMesh01:0');assert len(shape.verts)==26 and len(shape.tris)==16
changedNative=[]
allowed={'turret_math.hpp','math_tests.cpp','plugin.cpp','progression_panel.inl','CMakeLists.txt'}
for p in (e/'NATIVE_BEFORE').rglob('*'):
 if p.is_file() and p.read_bytes()!=(n/p.relative_to(e/'NATIVE_BEFORE')).read_bytes():assert p.name in allowed,p;changedNative.append(p.name)
assert set(changedNative)==allowed
for name in ['flame_surface.inl','engine_art_vfx.inl','flame_visual_math.hpp','charge_surface.inl','hologram_runtime.inl','combat_runtime.inl']:assert sha(n/name)==sha(e/'NATIVE_BEFORE'/name)
s=(n/'plugin.cpp').read_text();assert 'firePoint,*flameDirection,profile.range,firing,dt' in s and 'auto d=s.kind==tttd::TurretKind::Heavy?*flameDirection:' in s
assert 'flamePulse(s,progress,p,origin,d,' in s
for build in ['native','native-public']:
 assert '100% tests passed, 0 tests failed out of 5' in (e/f'TEST_{build}.log').read_text(encoding='utf-8-sig')
 result=subprocess.run([str(r/f'build/{build}/Release/TTTDMathTests.exe')],capture_output=True,text=True);assert result.returncode==0 and 'PASS 84 close/coincident/distant flame cases' in result.stdout
 (e/f'MATH_{build}.log').write_text(result.stdout)
report=dict(status='PASS',changedNative=changedNative,nifChangedBlocks=changed,activeGraph=active,rootController=None,rootExtras=extras,geometry='26 vertices / 16 triangles; all geometry/shader/alpha blocks byte-identical',legacyBlocks='serialized but unreachable from active root; no sequence/behavior attachment',FG='32 frame DDS, math, render, material and clone code unchanged',tests='5/5 DEV and PUBLIC; 84 new bore direction cases each',runtime='NOT_RUN; CTD resolution unverified')
(e/'VERIFICATION.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
