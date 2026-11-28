"""Mortar D: gather at the muzzle, then moving ribbons envelope the fire core.
Offline render only. No deployed assets, runtime hooks or balance values change.
"""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Vector
base=Path('G:/SkyrimDev/TTTD/Source/Tools/animate_cp026_review_c.py').read_text(encoding='utf-8')
exec(base.split("mode=next(")[0])
from bpy_extras.object_utils import world_to_camera_view
out=e/'PREVIEWS_D';out.mkdir(exist_ok=True);FRAMES=56

def ribbon(index):
 curve=bpy.data.curves.new(f'Independent_WrappingTrajectory_{index}','CURVE');curve.dimensions='3D';curve.bevel_depth=.016 if index<2 else .011;curve.bevel_resolution=2
 spline=curve.splines.new('POLY');spline.points.add(63)
 ob=bpy.data.objects.new(curve.name,curve);bpy.context.collection.objects.link(ob)
 mat=bpy.data.materials.new(f'Warm wrapping light {index}');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
 transparent=nt.nodes.new('ShaderNodeBsdfTransparent');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.40+.1*index,.065,1);em.inputs[1].default_value=2.1
 mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.5 if index<2 else .33
 nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);destnode=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(mix.outputs[0],destnode.inputs[0]);curve.materials.append(mat)
 return ob,spline,mix

s,start,dest,light=context('TTTD_Howitzer.nif',5.4)
center=Vector((0,2.0,1.5));s.camera.location=center+Vector((7,-5,4));s.camera.rotation_euler=(center-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=10
charge=[sprite(f'MortarGather_{i}','charge',(1,.40,.045)) for i in range(18)]
core=sprite('WarmMuzzleEnergy','charge',(1,.38,.03));flash=sprite('MortarReleaseFlash','flash')
flames=[sprite(f'FlyingFireCore_{i}') for i in range(9)];ribbons=[ribbon(i) for i in range(3)]
pixels=[]
def path(t):return start+(dest-start)*t+Vector((0,0,2.15*4*t*(1-t)))
frames=[12,19,32,43] if '--sample' in sys.argv else range(FRAMES)
for f in frames:
 u=max(0,min(1,(f-18)/32));pos=path(u);fired=18<=f<51
 tangent=((dest-start)+Vector((0,0,8.6*(1-2*u)))).normalized()
 if f<18:
  p=f/18
  for i,ob in enumerate(charge):
   phase=(i/18+p*.85)%1;radius=.65*(1-phase)+.025;angle=i*2.399+p*6
   place(ob,start+Vector((math.cos(angle)*radius,-.1*radius,math.sin(angle)*radius)),.07,.13,alpha=.5+.4*p)
  place(core,start,.10+.48*p*p,.10+.48*p*p,alpha=.3+.65*p)
  light.location=start;light.data.energy=8+100*p*p
 else:
  for ob in charge:ob.hide_render=True
  pulse=max(0,1-(f-18)/4);place(core,start,.65+.5*(1-pulse),.65+.5*(1-pulse),alpha=pulse)
  light.location=start if pulse>0 else pos;light.data.energy=155*pulse+(24 if fired else 0)
 pulse=max(0,1-abs(f-18)/3) if f>=18 else 0
 place(flash,start,.65+.45*(1-pulse),.65+.45*(1-pulse),alpha=pulse)
 for i,ob in enumerate(flames):
  angle=i*2.399+f*.3;offset=Vector((math.cos(angle)*.09,.04*math.sin(angle*2),math.sin(angle)*.09))
  size=.20+.045*math.sin(i+f*.8)
  place(ob,pos+offset,size,size*(1.5+.25*math.sin(f+i)),tangent+Vector((.2*math.sin(i),0,.25)),roll=.25*math.sin(i+f),alpha=.8 if fired else 0)
 lo=max(0,u-.40);hi=u+.042
 for k,(ob,spline,mix) in enumerate(ribbons):
  ob.hide_render=not fired
  for j,point in enumerate(spline.points):
   q=j/63;strand_lo=max(0,lo-(.018 if k==0 else (.035 if k==1 else 0)));t=strand_lo+(hi-strand_lo)*q;v=path(t)
   # The history follows the same parabola; near the moving head it bows above,
   # below and beside the fire core before converging just ahead of it.
   bow=math.sin(math.pi*max(0,(q-.63)/.37)) if q>.63 else 0
   depth=math.sin(q*6+f*.11)*.025*(1-q)
   # Keep the rear ends separate as in the user sketch. No shared tail vertex.
   # The head also remains open: only the front bows around the flame core.
   rear_spacing=.18*(1-q)+.07*q
   if k==0:v+=Vector((depth,0,rear_spacing+.28*bow+.025*math.sin(q*5)))
   elif k==1:v+=Vector((-depth,0,-rear_spacing-.28*bow-.02*math.sin(q*4)))
   else:v+=Vector((.08+.15*bow,0,.015*math.sin(q*6)))
   point.co=(*v,1);point.radius=.10+.90*math.sin(math.pi*q/2)**.6
  mix.inputs[0].default_value=(.5 if k<2 else .33)*max(0,min(1,(51-f)/3))
 focus=start if f<22 else pos
 projected=world_to_camera_view(s,s.camera,focus)
 pixels.append({'frame':f,'focus':[projected.x*560,(1-projected.y)*360],'phase':'포구 에너지 응축' if f<18 else ('발사 섬광' if f<22 else ('화염을 감싸는 궤적' if fired else '대기'))})
 save(s,'MORTAR',f)
(out/'FRAME_FOCUS.json').write_text(json.dumps(pixels,ensure_ascii=False,indent=2),encoding='utf-8')
print('CP026_MORTAR_D_RENDER_COMPLETE')
