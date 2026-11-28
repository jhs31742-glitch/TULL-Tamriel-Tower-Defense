"""Actual SSE NIF rigid sweep against fixed surfaces. Not a game test."""
import sys,math,json,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP005_ART_FIDELITY'
kind=sys.argv[sys.argv.index('--')+1]if '--'in sys.argv else 'Rapid'
if kind!='Rapid':E=ROOT/'evidence/CP006_DWEMER_VARIANTS'
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
model=ROOT/'assets/Data/meshes/TTTD/Towers'/('TTTD_'+kind+'.nif');n=NifFile(str(model))
def local(ob):
    x=ob.transform;m=Matrix([[x.rotation[i][j]for j in range(3)]for i in range(3)]).to_4x4()
    if ob.name=='HTPitch':m=Matrix.Identity(4) # neutralize the Howitzer rest pose
    for i in range(3):
        for j in range(3):m[i][j]*=x.scale
        m[i][3]=x.translation[i]/70
    return m
def world(ob):
    x=local(ob);p=ob.parent
    while p:x=local(p)@x;p=p.parent
    return x
fixed=[];moving=[]
for s in n.shapes:
    if s.name.startswith('HTFlashGeometry'):continue
    w=world(s);points=[w@Vector(tuple(v/70 for v in p))for p in s.verts]
    item=(s.name,s.parent.name,points,list(s.tris))
    (moving if s.parent.name in ('HTPitch','HTRecoil','HTBarrelSpin')else fixed).append(item)
def tree(items,elevation=0,recoil=0,spin=0):
    vertices=[];triangles=[];names=[];pivot=world(n.nodes['HTPitch']).translation;pitch=Matrix.Rotation(math.radians(elevation),4,'X');rotor=Matrix.Rotation(math.radians(spin),4,'Y')
    for name,parent,points,tris in items:
        off=len(vertices)
        for p in points:
            q=p-pivot
            if parent=='HTBarrelSpin':q=rotor@q
            if parent in ('HTRecoil','HTBarrelSpin'):q.y-=recoil/70
            vertices.append(pitch@q+pivot)
        triangles.extend(tuple(i+off for i in t)for t in tris);names.extend([name]*len(tris))
    return BVHTree.FromPolygons(vertices,triangles,all_triangles=True),names
f,fn=tree(fixed);fail=[];cases=0
# 1-degree elevation steps, both recoil endpoints, three rotor phases.
for deg in range(-15,86):
    for recoil in [0,{'Rapid':2,'Heavy':5,'LongRange':4,'Howitzer':7}[kind]]:
        for spin in ([0,40,80]if kind=='Rapid'else [0]):
            t,tn=tree(moving,deg,recoil,spin);pairs=f.overlap(t);cases+=1
            if pairs:fail.append({'elevation':deg,'recoil_units':recoil,'rotor_degrees':spin,'pairs':sorted(set((fn[i],tn[j])for i,j in pairs))})
result={'status':'PASS'if not fail else'FAIL','actual_nif':str(model),'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'cases':cases,'range_degrees':[-15,85],'surface_intersections':fail,'limitations':['Discrete sweep, not continuous collision proof','Does not validate Skyrim node update, recoil timing or performance','Bearing assembly/muzzle alignment require in-game review']}
(E/('RAPID_NIF_MOTION.json'if kind=='Rapid'else kind+'_NIF_MOTION.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(kind+'_NIF_MOTION',result['status'],cases,len(fail));assert not fail
