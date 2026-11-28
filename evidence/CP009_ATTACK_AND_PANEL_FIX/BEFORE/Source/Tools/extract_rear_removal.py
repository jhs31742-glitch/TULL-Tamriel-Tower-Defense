"""Blender: map named rear decoration triangles to the corrected immutable CP002 NIF."""
import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
ROOT=Path(r'G:\SkyrimDev\TTTD');BASE=ROOT/'evidence/CP002_MESH_RENDER_FIX/CANDIDATE/Data/meshes/TTTD/TTTD_HoverTurret.nif'
prefixes=('Rear_control_and_cooling_housing','Rear_maintenance_cover','Upper_spine','Spine_inlay','Side_electronics_housing','Side_housing_lid','Cooling_slot','Status_light','Receiver_fastener','Armoured_service_hose','Rear_module_brace')
def key(points):return tuple(sorted(tuple(round(float(v)*1000)for v in p)for p in points))
bpy.ops.wm.open_mainfile(filepath=r'G:\SkyrimDev\HoverTurret_Prototype_R6\Source\HT_HoverTurret_R6.blend')
selected={};objects=[]
for ob in bpy.context.scene.objects:
    if ob.type!='MESH' or not any(ob.name==p or ob.name.startswith(p+'.')for p in prefixes):continue
    matrix=ob.parent.matrix_world.inverted()@ob.matrix_world;ob.data.calc_loop_triangles();count=0
    for tri in ob.data.loop_triangles:
        material=ob.material_slots[tri.material_index].material.name
        name=ob.parent.name+'_'+material
        points=[tuple((matrix@ob.data.vertices[v].co)*70)for v in tri.vertices]
        selected.setdefault(name,set()).add(key(points));count+=1
    objects.append({'name':ob.name,'triangles':count})
mesh=NifFile(str(BASE));remove={};missing=[]
for shape in mesh.shapes:
    intended=selected.get(shape.name,set());found=set();indices=[]
    for i,tri in enumerate(shape.tris):
        k=key([shape.verts[v]for v in tri])
        if k in intended:indices.append(i);found.add(k)
    if intended-found:missing.append({'shape':shape.name,'unmapped':len(intended-found)})
    if indices:remove[shape.name]=indices
assert objects and remove and not missing,missing
result={'baseline_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),'objects':objects,'remove_triangle_indices':remove,'triangle_count':sum(map(len,remove.values()))}
path=ROOT/'Source/Tools/rear_removal.json';path.write_text(json.dumps(result,indent=2))
print('REAR_REMOVAL_MATCHED',len(objects),'objects',result['triangle_count'],'triangles')
