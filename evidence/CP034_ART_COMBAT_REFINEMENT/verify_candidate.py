from pathlib import Path
import sys,struct,json,hashlib
e=Path(__file__).parent;r=e.parents[1];data=e/'CANDIDATE/Data'
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
sys.path.insert(0,str(r/'.work/disasm_deps'))
from pyn.pynifly import NifFile
import pefile
rows=[]
for path in sorted((data/'meshes').rglob('*.nif')):
 raw=path.read_bytes();head,_,blocks,tail,types,indices=scope['parse'](raw)
 assert tail==struct.pack('<II',1,0)
 assert set(types)<={'NiNode','BSTriShape','BSEffectShaderProperty','NiAlphaProperty'},types
 children={};flags={}
 for i,b in enumerate(blocks):
  if types[indices[i]]!='NiNode':continue
  extra=struct.unpack_from('<I',b,4)[0];at=12+extra*4
  flags[i]=struct.unpack_from('<I',b,at)[0];pos=at+4+12+36+4+4
  count=struct.unpack_from('<I',b,pos)[0]
  children[i]=struct.unpack_from('<'+'i'*count,b,pos+4)
  assert all(0<=x<len(blocks) for x in children[i])
 visited=set()
 def walk(i,ancestors):
  assert i not in ancestors,'cycle';visited.add(i)
  for k in children.get(i,[]):walk(k,ancestors|{i})
 walk(0,set());assert len(children[0])==1
 axis=children[0][0];assert axis in children and not flags[axis]&1
 assert all(flags[k]&1 for k in children[axis]),'effect groups must start hidden until world placement'
 n=NifFile(str(path));assert 'AS_CirclePose' in n.nodes
 for sh in n.shapes:
  assert sh.shader_block_name=='BSEffectShaderProperty'
  assert sh.shader.properties.Shader_Flags_1==0x80000000
  assert sh.shader.properties.Shader_Flags_2==0x10
  for value in sh.shader.textures.values():
   if value:assert (data/value.replace('\\','/')).is_file(),value
 rows.append(dict(path=str(path.relative_to(data)),blocks=len(blocks),scene_objects=len(visited),groups=len(children[axis]),sha256=hashlib.sha256(raw).hexdigest()))
native=r/'Source/Native';before=e/'NATIVE_BEFORE'
allowed={'CMakeLists.txt','engine_art_vfx.inl','engine_adapters.hpp','math_tests.cpp','plugin.cpp','shot_trace.hpp','transport_runtime.inl','visual_trail.hpp'}
for old in before.iterdir():
 if old.is_file() and old.name not in allowed:assert old.read_bytes()==(native/old.name).read_bytes(),old.name
assert 'Beam.nif' not in (native/'engine_art_vfx.inl').read_text()
assert 'CP031\\\\Meteor.nif' not in (native/'engine_art_vfx.inl').read_text()
for folder,flag in [('native','ON'),('native-public','OFF')]:
 dll=r/'build'/folder/'Release/TTTDNative.dll';pe=pefile.PE(str(dll));assert pe.FILE_HEADER.Machine==0x8664
 assert {'SKSEPlugin_Version','SKSEPlugin_Query','SKSEPlugin_Load'}<={s.name.decode() for s in pe.DIRECTORY_ENTRY_EXPORT.symbols if s.name}
 assert f'TTTD_DEVELOPER_FEATURES:BOOL={flag}' in (r/'build'/folder/'CMakeCache.txt').read_text()
names={0:'Rapid',2:'LongRange',3:'Howitzer'}
oldlog=r/'evidence/CP033_USER_TEST_TRIAGE';analysis=json.loads((oldlog/'LOG_ANALYSIS.json').read_text(encoding='utf-8'));lines=(oldlog/'USER_20261127_123745_125526.log').read_text(encoding='utf-8').splitlines()
import re
unchanged_intended=[]
for s in analysis['shots']:
 if s['kind']==0 and s.get('contact') and s['hp_before']>0 and abs(s['hp_before']-s['hp_after'])<.001:
  contact=lines[s['contact_line']-1];actual=re.search(r'target=(\w+)',contact)[1]
  if actual==s['target']:unchanged_intended.append(s['id'])
assert unchanged_intended==[]
result=dict(assets=rows,unrelated_native_files='byte-identical',runtime_policy='SE1.5.97 + AE1.6.1170 unchanged',old_rapid_live_intended_contacts_with_unchanged_hp=unchanged_intended,game='NOT_RUN; visual and damage success unverified')
(e/'VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
