import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP054_FG_VISIBLE_FLAME';sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
src=NifFile(str(e/'Flame_CP053.nif'));sh=next(x for x in src.shapes if x.name=='BrightGlowMesh01:0');samples=json.loads((e/'FLAME_SAMPLES.json').read_text());bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=16;scene.render.resolution_x=1000;scene.render.resolution_y=560;scene.render.resolution_percentage=100;scene.world.color=(.04,.035,.028);scene.view_settings.view_transform='Standard';scene.view_settings.look='Medium High Contrast';scene.view_settings.exposure=0
camera=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camera);scene.collection.objects.link(cam);scene.camera=cam;camera.type='ORTHO';camera.ortho_scale=12
tex=bpy.data.images.load(str(e/'CANDIDATE/Data/textures/TTTD/CP054/FG_FireFlipbook.dds'));smoke=bpy.data.images.load(str(r/'assets/Data/textures/TTTD/CP038/vaportile01.dds'))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,4,-1.9));floor=bpy.context.object;floor.name='ground';mat=bpy.data.materials.new('ground');mat.diffuse_color=(.045,.037,.028,1);floor.data.materials.append(mat)
light=bpy.data.lights.new('Area','AREA');light.energy=1700;light.shape='DISK';light.size=8;ob=bpy.data.objects.new('Area',light);scene.collection.objects.link(ob);ob.location=(1,3,9)
objects=[];scale=.012;direction=Vector((0,1,0));times=[.16,.45,.8,1.15]
for view,loc in [('SIDE',(11,3,4)),('OBLIQUE',(7,-6,4.5))]:
 cam.location=loc;target=Vector((0,4.5,0));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 for time in times:
  for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)
  objects=[]
  for row in [s for s in samples if abs(s['time']-time)<.001 and s['opacity']>0]:
   i=row['i'];haze=i>=40;center=Vector((row['x'],row['y'],row['z']))*scale;normal=(cam.location-center).normalized();right=direction.cross(normal).normalized();up=normal.cross(right).normalized();c=math.cos(row['roll']);sn=math.sin(row['roll']);x=(right*c+up*sn)*(row['width']/52.746422)*scale;y=(up*c-right*sn)*(row['height']/45.135578)*scale
   verts=[tuple(center+x*v[0]+y*v[1]) for v in sh.verts];mesh=bpy.data.meshes.new('FGPatch');mesh.from_pydata(verts,[],sh.tris);mesh.update();uv=mesh.uv_layers.new(name='NIF_UV')
   for loop in mesh.loops:
    u,v=sh.uvs[loop.vertex_index]
    if not haze:u=(row['frame']%8)*.125+.5/2048+u*(.125-1/2048);v=(row['frame']//8)*.25+.5/1024+v*(.25-1/1024)
    uv.data[loop.index].uv=(u,1-v)
   ob=bpy.data.objects.new('FG_'+str(i),mesh);scene.collection.objects.link(ob);objects.append(ob);m=bpy.data.materials.new('FGShader');m.use_nodes=True;nodes=m.node_tree.nodes;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial');image=nodes.new('ShaderNodeTexImage');image.image=smoke if haze else tex;transparent=nodes.new('ShaderNodeBsdfTransparent');emission=nodes.new('ShaderNodeEmission');emission.inputs['Strength'].default_value=.6 if haze else 1.1;mult=nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=row['opacity'];m.node_tree.links.new(image.outputs['Alpha'],mult.inputs[0])
   if haze:emission.inputs['Color'].default_value=(.22,.2,.18,1)
   else:m.node_tree.links.new(image.outputs['Color'],emission.inputs['Color'])
   mix=nodes.new('ShaderNodeMixShader');m.node_tree.links.new(mult.outputs[0],mix.inputs[0]);m.node_tree.links.new(transparent.outputs[0],mix.inputs[1]);m.node_tree.links.new(emission.outputs[0],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],out.inputs['Surface']);ob.data.materials.append(m)
  scene.render.filepath=str(e/f'FG_{view}_{str(time).replace(".","_")}.png');bpy.ops.render.render(write_still=True)
