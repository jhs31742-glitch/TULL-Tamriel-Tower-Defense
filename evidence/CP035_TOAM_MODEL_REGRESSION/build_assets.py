from pathlib import Path
import subprocess,sys,json,shutil,hashlib
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data';folder=data/'meshes/TTTD/CP035';folder.mkdir(parents=True,exist_ok=True)
donor=r/'assets/Data/meshes/TOAM/Arcana/VFX/Arcana_Beam.nif'
assert hashlib.sha256(donor.read_bytes()).hexdigest()=='47c3fbeb6592c2a787377d9457665863535b052b935ab703486269e1178f2068'
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
reports=[]
for name in ['Rapid','Ice','Meteor','Flame','Charge']:
 inputs=[r/f'assets/Data/meshes/TTTD/CP034/{name}.nif'] if name!='Charge' else [r/'assets/Data/meshes/TTTD/CP034/ColdCharge.nif',r/'assets/Data/meshes/TTTD/CP034/WarmCharge.nif']
 destination=folder/(name+'.nif');result=subprocess.run([str(e/'AUTHOR_BUILD/Release/asset_author.exe'),str(donor),str(destination),*[str(x) for x in inputs]],text=True,capture_output=True)
 assert result.returncode==0,(result.stdout,result.stderr);print(result.stdout.strip())
 n=NifFile(str(destination));assert n.root.blockname=='BSFadeNode' and 'AS_CirclePose' in n.nodes
 shapes=sum(len(NifFile(str(p)).shapes) for p in inputs);assert len(n.shapes)==shapes
 for sh in n.shapes:
  assert sh.shader_block_name=='BSEffectShaderProperty' and sh.has_alpha_property
  for value in sh.shader.textures.values():
   if value:
    rel=value.replace('\\','/');dst=data/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'assets/Data'/rel,dst)
 reports.append(dict(name=name,root=n.root.blockname,shapes=shapes,bytes=destination.stat().st_size,sha256=hashlib.sha256(destination.read_bytes()).hexdigest()))
(e/'ASSET_AUDIT.json').write_text(json.dumps(reports,indent=2))
ops=[dict(formid=f'{0x832+i:06X}:TULL Tamriel Tower Defense.esp',field_path='Model.File',value='TTTD\\CP035\\'+('Rapid' if i<8 else 'Ice' if i<16 else 'Meteor' if i<24 else 'Flame' if i<27 else 'Charge')+'.nif') for i in range(30)]
(e/'MODEL_LINK_OPS.json').write_text(json.dumps(ops,indent=2));print(json.dumps(reports,indent=2))
