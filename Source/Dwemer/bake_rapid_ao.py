"""Bake modest local contact shading into actual NIF vertex colors.
This changes a 3D asset, not a concept illustration. Keep emissive parts unshaded.
"""
import sys,math,json
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP005_ART_FIDELITY'
kind=sys.argv[sys.argv.index('--')+1]if '--'in sys.argv else 'Rapid'
if kind!='Rapid':E=ROOT/'evidence/CP006_DWEMER_VARIANTS'
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import ShaderFlags2
path=ROOT/'assets/Data/meshes/TTTD/Towers'/('TTTD_'+kind+'.nif');n=NifFile(str(path))
def matrix(ob):
    x=ob.transform;m=Matrix([[x.rotation[i][j]for j in range(3)]for i in range(3)]).to_4x4()
    for i in range(3):
        for j in range(3):m[i][j]*=x.scale
        m[i][3]=x.translation[i]/70
    return m
def world(ob):
    m=matrix(ob);p=ob.parent
    while p:m=matrix(p)@m;p=p.parent
    return m
vertices=[];triangles=[];shapes=[]
for s in n.shapes:
    if s.name.startswith('HTFlashGeometry'):continue
    w=world(s);p=[w@Vector(tuple(v/70 for v in point))for point in s.verts];offset=len(vertices)
    vertices.extend(p);triangles.extend(tuple(v+offset for v in t)for t in s.tris);shapes.append((s,w,p))
tree=BVHTree.FromPolygons(vertices,triangles,all_triangles=True);cache={};statistics=[]
for s,w,points in shapes:
    if 'Crystal' in s.name or 'Rune' in s.name:continue
    normal_matrix=w.to_3x3().inverted().transposed();colors=[]
    for point,normal in zip(points,s.normals):
        normal=(normal_matrix@Vector(normal)).normalized();key=tuple(round(v,5)for v in (*point,*normal))
        shade=cache.get(key)
        if shade is None:
            seed=Vector((0,0,1))if abs(normal.z)<.8 else Vector((1,0,0));u=normal.cross(seed).normalized();v=normal.cross(u)
            dirs=[normal,(normal+u*.8).normalized(),(normal-u*.8).normalized(),(normal+v*.8).normalized(),(normal-v*.8).normalized()]
            occlusion=0
            for d in dirs:
                hit=tree.ray_cast(point+normal*.0015,d,.13)
                if hit[0]is not None:occlusion+=1-hit[3]/.13
            shade=1-.35*occlusion/len(dirs);cache[key]=shade
        colors.append((shade,shade,shade,1))
    s.set_colors(colors);s.shader.properties.Shader_Flags_2|=int(ShaderFlags2.VERTEX_COLORS);s.save_shader_attributes()
    statistics.append({'shape':s.name,'vertices':len(colors),'min':min(c[0]for c in colors),'mean':sum(c[0]for c in colors)/len(colors)})
if kind!='Rapid':
    canonical=NifFile(str(ROOT/'assets/Data/meshes/TTTD/Towers/TTTD_Rapid.nif'))
    for s in n.shapes:
        if s.parent.name=='HTHoverBase':
            ref=next(x for x in canonical.shapes if x.name==s.name)
            if ref.colors:s.set_colors(ref.colors)
n.save();read=NifFile(str(path))
for record in statistics:
    s=next(s for s in read.shapes if s.name==record['shape']);assert len(s.colors)==len(s.verts) and s.shader.properties.Shader_Flags_2&int(ShaderFlags2.VERTEX_COLORS)
(E/('RAPID_AO_BAKE.json'if kind=='Rapid'else kind+'_AO_BAKE.json')).write_text(json.dumps({'status':'PASS','method':'5 hemisphere contact rays, 13cm reach, 35% maximum shading; vertex colors recorded in SSE NIF','unique_samples':len(cache),'shapes':statistics},indent=2),encoding='utf-8')
print('RAPID_AO_BAKE_COMPLETE',len(cache))
