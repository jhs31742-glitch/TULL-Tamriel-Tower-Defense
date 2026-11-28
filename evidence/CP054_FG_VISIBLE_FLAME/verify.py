from pathlib import Path
import json,hashlib,struct,subprocess,sys,re
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP054_FG_VISIBLE_FLAME';data=e/'CANDIDATE/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();s={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],s);a=s['parse']((e/'Flame_CP053.nif').read_bytes());b=s['parse']((data/'meshes/TTTD/CP031/Flame.nif').read_bytes());assert a[3:]==b[3:] and [i for i in range(len(a[2])) if a[2][i]!=b[2][i]]==[115]
active=set()
def visit(i):
 if i in active:return
 active.add(i);typ=b[4][b[5][i]];v=b[2][i]
 if typ in ['BSFadeNode','NiNode','NiBillboardNode','BSValueNode']:
  at=72+4*struct.unpack_from('<I',v,4)[0];n=struct.unpack_from('<I',v,at)[0]
  for c in struct.unpack_from('<'+'I'*n,v,at+4):visit(c)
visit(0);assert active=={0,115,80,81},active;assert not {88,92,94,97,110,112,114}.intersection(active)
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
old=NifFile(str(e/'Flame_CP053.nif'));new=NifFile(str(data/'meshes/TTTD/CP031/Flame.nif'));assert len(old.shapes)==len(new.shapes)
for x,y in zip(old.shapes,new.shapes):assert x.verts==y.verts and x.tris==y.tris and x.uvs==y.uvs
proc=subprocess.run([str(r/'evidence/CP048_VISIBLE_VFX_REFINEMENT/BUILD/Release/particle_audit.exe'),str(data/'meshes/TTTD/CP031/Flame.nif')],capture_output=True);assert proc.returncode==0;(e/'NIF_LOAD.txt').write_bytes(proc.stdout)
sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image
im=Image.open(data/'textures/TTTD/CP054/FG_FireFlipbook.dds').convert('RGBA');assert im.size==(2048,1024)
coverage=[]
for j in range(32):
 tile=im.crop(((j%8)*256,(j//8)*256,(j%8+1)*256,(j//8+1)*256));lo,hi=tile.getchannel('A').getextrema();assert lo==0 and hi>100;coverage.append([lo,hi])
# Existing charged, ordinary shot, lifecycle entry, and effect request functions are unchanged.
before=(e/'NATIVE_BEFORE/engine_art_vfx.inl').read_text(encoding='utf-8');now=(r/'Source/Native/engine_art_vfx.inl').read_text(encoding='utf-8')
def function(s,prefix):
 at=s.index(prefix);start=s.index('{',at);depth=0
 for i in range(start,len(s)):
  if s[i]=='{':depth+=1
  elif s[i]=='}':
   depth-=1
   if not depth:return s[at:i+1]
for prefix in ['void charge(','void shot(','void submit(','void request(','void flame(','void alpha(','RE::NiMatrix3 frame(','}else if(s.mode==Mode::Charge){',' if(s.mode==Mode::Charge){']:assert function(before,prefix)==function(now,prefix),prefix
assert 'alpha(node(s,"Cylinder09"),0)' not in now and 's.span/512.f' not in function(now,'bool poseFlameFG(')
changed=[]
for p in (e/'NATIVE_BEFORE').rglob('*'):
 if p.is_file() and p.read_bytes()!=(r/'Source/Native'/p.relative_to(e/'NATIVE_BEFORE')).read_bytes():assert p.name in {'engine_art_vfx.inl','plugin.cpp','progression_panel.inl','CMakeLists.txt'},p;changed.append(p.name)
assert (e/'NATIVE_BEFORE/charge_surface.inl').read_bytes()==(r/'Source/Native/charge_surface.inl').read_bytes()
for build in ['native','native-public']:assert '100% tests passed, 0 tests failed out of 5' in (e/f'TEST_{build}.log').read_text(encoding='utf-8-sig')
assert len(json.loads((e/'FLAME_SAMPLES.json').read_text()))==192
report=dict(status='PASS',NIF=dict(changedBlocks=[115],activeBlocks=sorted(active),oldRibbon=False,externalEmitterDependency=False,sourceGeometry='byte-identical CP038/CP053 BrightGlowMesh01:0'),texture=dict(size=im.size,frames=32,alphaExtrema=coverage),nativeModified=changed,nativeAdded=['flame_surface.inl','flame_visual_math.hpp','flame_visual_tests.cpp'],preservation='charge/shot/request/flame activation and all other Native files identical',mathChecks=69120,build='DEV/PUBLIC Release',tests='5/5 each',runtime='NOT_RUN; actual game display pending')
(e/'VERIFICATION.json').write_text(json.dumps(report,indent=2));print('FG scope, no active ribbon/old emitters, preserved GPU geometry, atlas alpha and 5/5 tests PASS')
