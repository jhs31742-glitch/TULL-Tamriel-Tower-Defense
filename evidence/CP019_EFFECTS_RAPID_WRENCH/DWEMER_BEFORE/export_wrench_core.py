"""Export approved B geometry as an SE static weapon with a coarse dropped-item capsule.
Grip axis follows the inspected vanilla DwarvenMace: local +Y toward head.
"""
import bpy,sys,math,json,struct
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile,BSXFlags,NiStringExtraData
from pyn.nifdefs import TransformBuf,ShaderFlags1,ShaderFlags2,bhkCapsuleShapeProps,NODEID_NONE
ROOT=Path(r'G:\SkyrimDev\TTTD');OUT=ROOT/'evidence/CP008_CORE_TEST';DATA=ROOT/'assets/Data'
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Wrench_B.blend'))
path=DATA/'meshes/TTTD/Weapons/TTTD_Wrench.nif';path.parent.mkdir(exist_ok=True)
nif=NifFile();nif.initialize('SKYRIMSE',str(path),'BSFadeNode','TTTDWrenchRoot');nif.root.flags=0x8000E
palette=['Bronze','Gold','Iron','Copper','Crystal','Rune','Dark','Pale'];batches={};chunks={}
def axis(p):return Vector((p.x*25,(p.z+.21)*25,-p.y*25))
def normalAxis(p):return Vector((p.x,p.z,-p.y)).normalized()
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    me=ob.data;me.calc_loop_triangles();matrix=ob.matrix_world;nm=matrix.to_3x3().inverted().transposed()
    mat=me.materials[0].name.split('.')[0];mat='Dark'if mat=='Grip'else mat;mi=palette.index(mat);tx,ty=mi%4,mi//4
    for tri in me.loop_triangles:
        chunk=chunks.get(mat,0);key=(mat,chunk);verts,tris,uvs,normals=batches.setdefault(key,([],[],[],[]))
        if len(verts)+3>60000:chunk+=1;chunks[mat]=chunk;verts,tris,uvs,normals=batches.setdefault((mat,chunk),([],[],[],[]))
        face=nm@me.polygons[tri.polygon_index].normal;major=max(range(3),key=lambda k:abs(face[k]));axes=[k for k in range(3)if k!=major];indices=[]
        for li in tri.loops:
            p=matrix@me.vertices[me.loops[li].vertex_index].co;indices.append(len(verts));verts.append(tuple(axis(p)));normals.append(tuple(normalAxis(nm@me.corner_normals[li].vector)))
            u=.15+.7*((p[axes[0]]*1.2+.5)%1);v=.15+.7*((p[axes[1]]*1.2+.5)%1);uvs.append(((tx+u)/4,1-(ty+v)/4))
        half=lambda value:struct.unpack('<e',struct.pack('<e',value))[0]
        a,b,c=[tuple(half(v)for v in uvs[i])for i in indices]
        if abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-10:
            for i,(u,v)in zip(indices,[(.2,.2),(.8,.2),(.5,.8)]):uvs[i]=((tx+u)/4,1-(ty+v)/4)
        tris.append(tuple(indices))
for (mat,chunk),(v,t,uv,n)in batches.items():
    shape=nif.createShapeFromData('Wrench_'+mat+'_'+str(chunk),v,t,uv,n,parent=nif.root)
    shape.set_texture('Diffuse',r'textures\TTTD\DW_Atlas_d.dds');shape.set_texture('Normal',r'textures\TTTD\DW_Atlas_n.dds');p=shape.shader.properties
    p.Shader_Type=0;p.Shader_Flags_1=int(ShaderFlags1.SPECULAR|ShaderFlags1.ZBUFFER_TEST);p.Shader_Flags_2=int(ShaderFlags2.ZBUFFER_WRITE);p.Glossiness=28;p.Spec_Str=.5;p.Spec_Color=(.75,.68,.53);p.Alpha=1
    if mat in ['Crystal','Rune']:
        p.Shader_Type=2;p.Shader_Flags_1|=int(ShaderFlags1.OWN_EMIT);p.Shader_Flags_2|=int(ShaderFlags2.GLOW_MAP);p.Emissive_Color=(.035,.42,.40,1);p.Emissive_Mult=1.5;shape.set_texture('Glow',r'textures\TTTD\DW_Atlas_g.dds')
    shape.save_shader_attributes()
xf=TransformBuf();xf.set_identity();xf.translation=tuple(axis(Vector((.02,0,.95))));nif.add_node('TTTDWrenchHead',xf,nif.root)
BSXFlags.New(nif,name='BSX',flags=3,parent=nif.root)
NiStringExtraData.New(nif,name='Prn',string_value='WeaponMace',parent=nif.root)
donor=NifFile(str(ROOT/'evidence/CP007_PROGRESS_AND_FOUR_SPELLS/VANILLA_DWEMER/meshes/weapons/dwarven/dwarvenmace.nif'))
source=donor.root.collision_object
material=source.body.shape.children[0].child.properties.bhkMaterial
props=source.body.properties;props.shapeID=NODEID_NONE;props.constraintCount=0;props.mass=4;props.translation=(0,0,0,0);props.center=(0,0,0,0)
coll=nif.root.add_collision(None,flags=source.flags);body=coll.add_body(props)
capsule=bhkCapsuleShapeProps();capsule.bhkMaterial=material
capsule.point1=(0,-17/70,0);capsule.point2=(0,33/70,0);capsule.bhkRadius=.05;capsule.radius1=.05;capsule.radius2=.05
body.add_shape(capsule);nif.save()
read=NifFile(str(path));assert read.root.collision_object.body.shape.blockname=='bhkCapsuleShape';assert 'TTTDWrenchHead'in read.nodes
assert any(x.name=='Prn' and x.string_data=='WeaponMace' for x in read.root.extra_data())
report={'path':str(path),'shapes':len(read.shapes),'triangles':sum(len(s.tris)for s in read.shapes),'collision':'coarse vanilla-layer clutter capsule, mass4; dropped-item game test required','grip':'own B -> vanilla mace +Y, grip origin centered','status':'SSE NIF export, independently parsed; not yet game-tested'}
(OUT/'WRENCH_NIF.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('WRENCH_NIF_EXPORT_COMPLETE',report)
