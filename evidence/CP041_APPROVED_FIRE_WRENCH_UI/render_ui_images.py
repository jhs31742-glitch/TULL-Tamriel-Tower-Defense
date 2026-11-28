from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector,Matrix
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP041_APPROVED_FIRE_WRENCH_UI';out=e/'UI_RENDERS';out.mkdir(exist_ok=True);scope={};exec((r/'Source/Tools/render_cp026_candidates.py').read_text().split('items=[')[0],scope);load=scope['load'];setup=scope['scene_setup'];NifFile=scope['NifFile']
for kind in (['Wrench'] if '--wrench-only' in sys.argv else ['Rapid','Heavy','LongRange','Howitzer','Wrench']):
 s=setup((0,.25,.8),3.8);s.cycles.samples=16;s.render.resolution_x=900;s.render.resolution_y=900;s.render.film_transparent=True
 for ob in list(s.objects):
  if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
 s.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.65
 for ob in s.objects:
  if ob.type=='LIGHT':ob.data.energy=850
 for pos,power in [((-3,3,4),550),((1,-3,3),650)]:
  bpy.ops.object.light_add(type='AREA',location=pos);ob=bpy.context.object;ob.data.energy=power;ob.data.size=4
 wrench=kind=='Wrench';path=e/'CANDIDATE/Data/meshes/TTTD/Weapons/TTTD_Wrench.nif' if wrench else r/f'assets/Data/meshes/TTTD/Towers/TTTD_{kind}.nif';objects=load(path,.012,tower=True);n=NifFile(str(path));shapes={sh.name:sh for sh in n.shapes}
 for ob in objects:
  if ob.name.startswith('HTBuff'):ob.hide_render=True;continue
  sh=shapes[ob.name];me=ob.data
  for poly in me.polygons:poly.use_smooth=True
  me.normals_split_custom_set_from_vertices(sh.normals)
  props=sh.shader.properties;glow=sh.shader.textures.get('Glow','')
  if glow:
   for mat in me.materials:
    nt=mat.node_tree;bs=next(node for node in nt.nodes if node.type=='BSDF_PRINCIPLED');color=tuple(props.Emissive_Color)[:3];bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=float(props.Emissive_Mult)
    if not wrench:
     texture=r/'assets/Data'/glow.replace('\\','/')
     if texture.exists():tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(texture),check_existing=True);nt.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
 points=[ob.matrix_world@v.co for ob in objects if not ob.hide_render for v in ob.data.vertices];lo=Vector(tuple(min(v[k] for v in points) for k in range(3)));hi=Vector(tuple(max(v[k] for v in points) for k in range(3)));center=(lo+hi)/2;span=max(hi-lo)
 if wrench:
  # Weapon-space axes differ from the tower. Derive the thin/long axes and
  # orient camera up toward the actual crystal/head, not a fixed world axis.
  extent=hi-lo;thin=min(range(3),key=lambda k:extent[k]);long=max(range(3),key=lambda k:extent[k]);other=3-thin-long
  direction=Vector((0,0,0));direction[thin]=-3;direction[other]=.7;direction[long]=.35
  head=next(ob for ob in objects if 'Crystal' in ob.name);head_center=sum((head.matrix_world@v.co for v in head.data.vertices),Vector())/len(head.data.vertices);up=Vector((0,0,0));up[long]=1 if head_center[long]>center[long] else -1
  back=direction.normalized();right=up.cross(back).normalized();up=back.cross(right).normalized();s.camera.location=center+direction*span;s.camera.rotation_euler=Matrix((right,up,back)).transposed().to_euler();target=center
  # A dark metal in a transparent studio needs a broad reflection source.
  # Keep the approved DDS and game material; correct the offline icon lighting.
  s.world.node_tree.nodes['Background'].inputs[0].default_value=(.4,.38,.34,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.9
  bpy.ops.object.light_add(type='AREA',location=center+back*span*1.3);light=bpy.context.object;light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler();light.data.energy=12*span*span;light.data.size=span*1.6
 else:s.camera.location=center+Vector((3.1,5,2.8));target=center
 if not wrench:s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler()
 s.camera.data.ortho_scale=span*1.3
 s.render.filepath=str(out/(kind+'.png'));bpy.ops.render.render(write_still=True)
print('CURRENT_NIF_TEXTURE_UI_RENDERS_COMPLETE')
