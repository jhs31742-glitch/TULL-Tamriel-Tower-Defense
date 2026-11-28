"""Meteor-like mortar example: irregular burning core and turbulent particles.
Offline only; no line/ribbon curves, installed writes or gameplay changes.
"""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Vector,Matrix
base=Path('G:/SkyrimDev/TTTD/Source/Tools/animate_cp026_review_c.py').read_text(encoding='utf-8')
exec(base.split('mode=next(')[0])
from bpy_extras.object_utils import world_to_camera_view
out=e/'PREVIEWS_E';out.mkdir(exist_ok=True);FRAMES=56
s,start,dest,light=context('TTTD_Howitzer.nif',5.4)
center=Vector((0,2,1.5));s.camera.location=center+Vector((7,-5,4));s.camera.rotation_euler=(center-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=10
charge=[sprite(f'Gather_{i}','charge',(1,.40,.045)) for i in range(18)];core=sprite('MuzzleCharge','charge',(1,.38,.03));flash=sprite('ReleaseFlash','flash')
cdata=data;data=e/'ART_CANDIDATE_E/Data';body=load(data/'meshes/TTTD/TTTD_MeteorCore_E.nif');data=cdata
body_initial={ob:ob.matrix_world.copy() for ob in body}
for ob in body:
 if 'Crust' in ob.name:
  mat=ob.data.materials[0];nt=mat.node_tree;destnode=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');bs=nt.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Base Color'].default_value=(.06,.022,.008,1);bs.inputs['Roughness'].default_value=.95;nt.links.new(bs.outputs[0],destnode.inputs[0])
head=[sprite(f'HeadFlame_{i}') for i in range(20)];tail=[sprite(f'WakeFire_{i}') for i in range(45)];sparks=[sprite(f'Ember_{i}','flash') for i in range(18)]
smoke=[sprite(f'SmokeWisp_{i}','charge') for i in range(20)]
for ob in smoke:
 nt=ob.data.materials[0].node_tree;mix=next(n for n in nt.nodes if n.type=='MIX_SHADER');bs=nt.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Base Color'].default_value=(.07,.06,.048,1);bs.inputs['Roughness'].default_value=1;nt.links.new(bs.outputs[0],mix.inputs[2])
 tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE');alpha=next(n for n in nt.nodes if n.type=='MATH');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=3;mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';nt.links.new(tex.outputs['Alpha'],mult.inputs[0]);nt.links.new(noise.outputs['Fac'],mult.inputs[1]);nt.links.new(mult.outputs[0],alpha.inputs[0])
def path(t):return start+(dest-start)*t+Vector((0,0,2.15*4*t*(1-t)))
def direction(t):return ((dest-start)+Vector((0,0,8.6*(1-2*t)))).normalized()
pixels=[];frames=[12,19,32,43] if '--sample' in sys.argv else range(FRAMES)
for f in frames:
 u=max(0,min(1,(f-18)/32));pos=path(u);fired=18<=f<51;tangent=direction(u)
 if f<18:
  p=f/18
  for i,ob in enumerate(charge):
   phase=(i/18+p*.85)%1;radius=.65*(1-phase)+.025;angle=i*2.399+p*6
   place(ob,start+Vector((math.cos(angle)*radius,-.1*radius,math.sin(angle)*radius)),.07,.13,alpha=.5+.4*p)
  place(core,start,.10+.48*p*p,.10+.48*p*p,alpha=.3+.65*p);light.location=start;light.data.energy=8+100*p*p
 else:
  for ob in charge:ob.hide_render=True
  pulse=max(0,1-(f-18)/4);place(core,start,.65+.5*(1-pulse),.65+.5*(1-pulse),alpha=pulse)
  light.location=start if pulse>0 else pos;light.data.energy=155*pulse+(50 if fired else 0)
 pulse=max(0,1-abs(f-18)/3) if f>=18 else 0;place(flash,start,.65+.45*(1-pulse),.65+.45*(1-pulse),alpha=pulse)
 rotation=tangent.to_track_quat('Y','Z').to_matrix().to_4x4()@Matrix.Rotation(f*.13,4,'Y')
 for ob in body:ob.hide_render=not fired;ob.matrix_world=Matrix.Translation(pos)@rotation@body_initial[ob]
 for i,ob in enumerate(head):
  a=i*2.399+f*.33;rad=.10+.07*math.sin(i+f*.7);offset=Vector((math.cos(a)*rad,.07*math.sin(a),math.sin(a)*rad))
  size=.22+.055*math.sin(i*2+f*.9);place(ob,pos+offset-tangent*.06,size,size*1.7,-tangent+Vector((.15*math.sin(i),0,.15)),roll=.3*math.sin(i+f*.4),alpha=.8 if fired else 0)
 for i,ob in enumerate(tail):
  age=.02+(i+.5)/45*.36;t=u-age;relative=age/.38;a=i*2.399+f*.4
  spread=.06+.14*relative;offset=Vector((math.cos(a)*spread,0,math.sin(a)*spread+.12*relative))
  size=(.30-.13*relative)*(.85+.25*math.sin(f*.9+i));visible=fired and t>=0
  place(ob,path(max(0,t))+offset,size,size*(1.7+.4*math.sin(i+f)),-direction(max(0,t)),roll=.35*math.sin(i+f*.3),alpha=.75*(1-relative)**.65 if visible else 0)
 for i,ob in enumerate(smoke):
  age=.12+i/20*.38;t=u-age;a=i*2.399
  spread=.12+.42*age;offset=Vector((math.cos(a+f*.08)*spread,0,math.sin(a)*spread+.3*age))
  size=.45+.75*age;place(ob,path(max(0,t))+offset,size,size*1.15,roll=i*.7+f*.03,alpha=.42*(1-age/.6) if fired and t>0 else 0)
 for i,ob in enumerate(sparks):
  age=.02+i/18*.42;t=u-age;a=i*2.399;offset=Vector((math.sin(a)*age*.9,0,math.cos(a)*age*.8))
  place(ob,path(max(0,t))+offset,.025,.09,-direction(max(0,t)),alpha=.7 if fired and t>0 else 0)
 focus=start if f<22 else pos;projected=world_to_camera_view(s,s.camera,focus)
 pixels.append({'frame':f,'focus':[projected.x*560,(1-projected.y)*360],'phase':'포구 에너지 응축' if f<18 else ('발사 섬광' if f<22 else ('타오르는 메테오' if fired else '대기'))})
 save(s,'MORTAR',f)
(out/'FRAME_FOCUS.json').write_text(json.dumps(pixels,ensure_ascii=False,indent=2),encoding='utf-8')
assert not any(ob.type=='CURVE' for ob in bpy.context.scene.objects)
print('CP026_METEOR_E_COMPLETE')
