"""Non-colliding, normally hidden rune annulus. Does not alter turret body geometry."""
import sys,math,json
from pathlib import Path
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import TransformBuf,ShaderFlags1,ShaderFlags2
ROOT=Path(r'G:\SkyrimDev\TTTD');base=ROOT/'assets/Data/meshes/TTTD/Towers';reports=[]
for kind in ['Rapid','Heavy','LongRange','Howitzer']:
    path=base/('TTTD_'+kind+'.nif');n=NifFile(str(path));before={s.name:(s.verts,s.tris)for s in n.shapes}
    if 'HTBuffAura'in n.nodes:raise RuntimeError('Aura already present: do not duplicate')
    xf=TransformBuf();xf.set_identity();xf.scale=.001;node=n.add_node('HTBuffAura',xf,n.root)
    v=[];tri=[];uv=[];norm=[]
    for side in [1,-1]:
        for i in range(64):
            a=i*math.tau/64;b=(i+1)*math.tau/64
            for x,y in [(74*math.cos(a),74*math.sin(a)),(77*math.cos(a),77*math.sin(a)),(77*math.cos(b),77*math.sin(b)),(74*math.cos(b),74*math.sin(b))]:
                v.append((x,y,28));uv.append((.25+(.15+.7*(x/160+.5))/4,1-(1+.15+.7*(y/160+.5))/4));norm.append((0,0,side))
            j=len(v)-4;tri.extend([(j,j+1,j+2),(j,j+2,j+3)]if side==1 else[(j+2,j+1,j),(j+3,j+2,j)])
    s=n.createShapeFromData('HTBuffGeometry',v,tri,uv,norm,parent=node);s.set_texture('Diffuse',r'textures\TTTD\DW_Atlas_d.dds');s.set_texture('Normal',r'textures\TTTD\DW_Atlas_n.dds');s.set_texture('Glow',r'textures\TTTD\DW_Atlas_g.dds');p=s.shader.properties
    p.Shader_Type=2;p.Shader_Flags_1=int(ShaderFlags1.OWN_EMIT|ShaderFlags1.ZBUFFER_TEST);p.Shader_Flags_2=int(ShaderFlags2.ZBUFFER_WRITE|ShaderFlags2.GLOW_MAP);p.Emissive_Color=(.82,.4,.045,1);p.Emissive_Mult=3;p.Alpha=1;s.save_shader_attributes();n.save()
    reread=NifFile(str(path));assert all((reread.shape_dict[name].verts,reread.shape_dict[name].tris)==geometry for name,geometry in before.items())
    reports.append({'kind':kind,'body_unchanged':True,'indicator':'normally hidden glow annulus, native instance scale controls it','triangles_added':len(tri)})
(ROOT/'evidence/CP008_CORE_TEST/BUFF_INDICATOR.json').write_text(json.dumps(reports,indent=2),encoding='utf-8');print('BUFF_INDICATORS_COMPLETE')
