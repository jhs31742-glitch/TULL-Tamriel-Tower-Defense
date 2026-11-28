from pathlib import Path
import sys,subprocess,json
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
e=Path(__file__).parent;n=NifFile(str(e/'FAILED_FIRE.nif'));lines=['ROOT CP030_Fire','NODEFLAGS - 524302']
for s in n.shapes:
 p=s.shader.properties;tex=s.shader.textures['Diffuse'];col=list(p.baseColor)
 lines.append('MESH '+s.name+' - '+tex+' '+' '.join(map(str,col))+f' {p.baseColorScale} 1 0 1 1 1 1 3 {len(s.verts)} {len(s.tris)}')
 lines.extend(' '.join(map(str,(*v,*uv,*normal))) for v,uv,normal in zip(s.verts,s.uvs,s.normals))
 lines.extend(' '.join(map(str,t)) for t in s.tris)
spec=e/'CONTROLLED_FIRE.nifspec';spec.write_text('\n'.join(lines)+'\n')
dest=e/'CANDIDATE/Data/meshes/TTTD/CP030_RebuiltFire.nif'
subprocess.run(['G:/SkyrimDev/BasicAttackMagic/parallel/S03_NIF_ASSEMBLY/work/build/nifbuild.exe',str(spec),str(dest)],check=True)
scope={};exec(Path('G:/SkyrimDev/TTTD/Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
rows=[]
for path in [e/'FAILED_FIRE.nif',dest]:
 raw=path.read_bytes();head,offset,blocks,tail,types,indices=scope['parse'](raw)
 rows.append({'path':str(path),'header':head.hex(),'footer':tail.hex(),'blocks':[{'type':types[indices[i]],'size':len(b),'hex':b.hex()} for i,b in enumerate(blocks)]})
(e/'CONTROLLED_REBUILD.json').write_text(json.dumps(rows,indent=2))
for row in rows:print(row['path'],[(b['type'],b['size']) for b in row['blocks']])
