from pathlib import Path
import sys,struct,json,hashlib,shutil
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
e=Path(__file__).parent;data=e/'AURA_REVIEW/Data';mesh=data/'meshes/TTTD';tex=data/'textures/TTTD/CP030';mesh.mkdir(parents=True,exist_ok=True);tex.mkdir(parents=True,exist_ok=True)
mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/[TULL] Path of TULLBUNG 1.0.5')
source=mod/'meshes/PathOfTULLBUNG/Stage15/Barrier/TULL_Barrier_GlyphRise.nif'
scope={};exec(Path('G:/SkyrimDev/TTTD/Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
raw=source.read_bytes();head,offset,blocks,tail,types,indices=scope['parse'](raw);changed=[]
for i,block in enumerate(blocks):
 if types[indices[i]]!='BSEffectShaderProperty':continue
 length=struct.unpack_from('<I',block,36)[0];old=block[40:40+length].decode();path=old.replace('\\','/');path=path if path.lower().startswith('textures/') else 'textures/'+path
 shutil.copy2(mod/path,tex/'AuraGlyph.dds')
 new=b'textures\\TTTD\\CP030\\AuraGlyph.dds';block=block[:36]+struct.pack('<I',len(new))+new+block[40+length:];block=bytearray(block)
 # Keep original falloff/alpha/controller links and timing. Only RGB is red.
 struct.pack_into('<3f',block,60+len(new),1,.035,.012);blocks[i]=bytes(block);changed.append(i)
for i,b in enumerate(blocks):struct.pack_into('<I',head,offset+i*4,len(b))
result=bytes(head)+b''.join(blocks)+tail;dest=mesh/'CP030_MaintenanceAura.nif';dest.write_bytes(result)
check=NifFile(str(dest));assert len(check.shapes)==12
after=scope['parse'](result)[2];original=scope['parse'](raw)[2]
assert all(a==b for i,(a,b) in enumerate(zip(original,after)) if i not in changed)
report={'source':str(source),'candidate':str(dest),'blocks':len(blocks),'changedShaderBlocks':changed,'unchangedBlocks':len(blocks)-len(changed),'preserved':'all geometry, controller graphs, billboard nodes and original timing','approval':'PENDING; isolated preview only','runtime':'NOT_RUN','sha256':hashlib.sha256(result).hexdigest()}
(e/'AURA_ASSET.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
