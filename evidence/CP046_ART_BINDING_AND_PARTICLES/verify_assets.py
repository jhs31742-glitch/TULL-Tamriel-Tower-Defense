from pathlib import Path
import json,struct,sys,re,hashlib,math
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data';scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
reports=json.loads((e/'ASSET_VERIFICATION.json').read_text())['reports'];assert len(reports)==14
sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image
for row in reports:
 p=data/row['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
 if p.suffix=='.dds':
  im=Image.open(p);im.load();assert im.width>0 and im.height>0
  if 'Folded' in p.name:assert p.read_bytes()[84:88]==b'DXT5' and struct.unpack_from('<I',p.read_bytes(),28)[0]==11
def graph(a):
 nodes={i for i,t in enumerate(a[5]) if a[4][t] in ['NiNode','BSFadeNode','BSValueNode']};seen=set()
 def visit(i):
  if i in seen:return
  seen.add(i)
  if i not in nodes:return
  b=a[2][i];extra=struct.unpack_from('<I',b,4)[0];at=72+extra*4;n=struct.unpack_from('<I',b,at)[0]
  for child in struct.unpack_from('<'+'I'*n,b,at+4):visit(child)
 visit(0);return seen
summary=[]
for name in ['Beam','Flame','Meteor']:
 rel=f'meshes/TTTD/CP031/{name}.nif';old=parse((e/'ASSETS_BEFORE'/rel).read_bytes());new=parse((data/rel).read_bytes());assert old[3:]==new[3:];changed=[i for i,b in enumerate(new[2]) if old[2][i]!=b]
 if name=='Beam':assert changed==[4,8,11,15]
 if name=='Flame':
  assert 98 in changed and all(new[2][i]==old[2][i] for i in range(96,109) if i!=98)
  reachable=graph(new);assert 95 in reachable and 97 in reachable
  assert not any(new[4][new[5][i]]=='BSValueNode' for i in reachable)
 if name=='Meteor':assert 87 in changed and all(new[4][new[5][i]]=='BSEffectShaderProperty' for i in changed if i!=87)
 for b in new[2]:
  for m in re.finditer(rb'textures\\[A-Za-z0-9_\\ .-]+\.dds',b,re.I):
   path=m.group().decode().replace('\\','/');assert path.lower().startswith('textures/tttd/'),path
   assert (data/path).exists() or (r/'assets/Data'/path).exists(),path
 summary.append(dict(name=name,changedBlocks=changed))
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
asset=Path('H:/Modding 2/File Mod Skyrim SE/mods/[LED]Embers XD/meshes/MPS/MPSFireBoltFire01.nif');n=NifFile(str(asset));rot=n.nodes['MPSFireBoltFire01'].transform.rotation;axis=[float(rot[k][2]) for k in range(3)];composed=[-axis[0],-axis[1],axis[2]];assert abs(composed[0])<.001 and composed[1]<-.999 and abs(composed[2])<.001
source=parse((e/'ASSETS_BEFORE/meshes/TTTD/CP031/Beam.nif').read_bytes())[2][3];maxr=max(abs(struct.unpack_from('<f',source,116+i*28)[0]) for i in range(1105))
for row in range(65):
 rad=struct.unpack_from('<f',source,116+row*17*28)[0]
 for col in range(17):
  at=116+(row*17+col)*28;x,y,z=struct.unpack_from('<fff',source,at);u,v=struct.unpack_from('<ee',source,at+16);assert abs(u-y/512)<.0001 and abs(.5+.5*rad/maxr*math.cos(v*math.tau)-(.5+x/(2*maxr)))<.0001
bindings=set(re.findall(r'vm->RegisterFunction\("([^"]+)","TTTDNative"',(r/'Source/Native/plugin.cpp').read_text(encoding='utf-8')));declarations=set(re.findall(r'\bFunction\s+(\w+)\(', (r/'Source/Scripts/TTTDNative.psc').read_text(),re.I));assert bindings==declarations and len(bindings)==8
for p in (r/'Source/Scripts').glob('*.psc'):assert p.read_bytes()==(r/'assets/Data/Source/Scripts'/p.name).read_bytes()
result=dict(status='PASS',assetCount=14,mortarAxis=composed,MPSsha=hashlib.sha256(asset.read_bytes()).hexdigest(),scope=summary,activeDirectVFXTextures='TTTD namespace only',flame='own emitter reachable; external ADDN branches unreachable',originalUVProjection='1105 grid vertices matched',nativeDeclarations='8/8; packaged sources synchronized',engine='UNTESTED')
(e/'POSE_CONTRACT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
