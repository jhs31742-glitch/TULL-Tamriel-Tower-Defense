"""Review C: detached ballistic trail, individual fire tongues, charge and muzzle flash.
Offline application examples only, not Skyrim playback or an implemented emitter.
"""
from pathlib import Path
import bpy,math,sys,random
from mathutils import Vector,Matrix
base=Path('G:/SkyrimDev/TTTD/Source/Tools/animate_cp026_review_b.py').read_text(encoding='utf-8')
exec(base.split('mode=sys.argv[-1]')[0])
olddata=data;data=e/'ART_CANDIDATE_C/Data';out=e/'PREVIEWS_C';out.mkdir(exist_ok=True)
FRAMES=48
random.seed(314)

def sprite(name,kind='fire',color=(1,1,1)):
 filename={'fire':'TTTD_FireParticle_C.nif','charge':'TTTD_ChargeParticle_C.nif','flash':'TTTD_MuzzleFlash_C.nif'}[kind]
 ob=load(data/'meshes/TTTD'/filename)[0];ob.name=name
 nt=ob.data.materials[0].node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION');tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
 mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(*color,1);nt.links.new(tex.outputs['Color'],mult.inputs[1]);nt.links.new(mult.outputs[0],em.inputs[0]);em.inputs[1].default_value=2.4
 return ob

def place(ob,pos,width,length,up=(0,0,1),roll=0,alpha=1):
 pos=Vector(pos);up=Vector(up).normalized();view=(bpy.context.scene.camera.location-pos).normalized();right=up.cross(view).normalized();vertical=view.cross(right).normalized()
 a=right*math.cos(roll)+vertical*math.sin(roll);b=vertical*math.cos(roll)-right*math.sin(roll)
 rot=Matrix(((a.x,view.x,b.x),(a.y,view.y,b.y),(a.z,view.z,b.z))).to_4x4()
 ob.matrix_world=Matrix.Translation(pos)@rot@Matrix.Diagonal(Vector((max(.001,width),1,max(.001,length),1)))
 ob.hide_render=alpha<=.002
 nt=ob.data.materials[0].node_tree
 mix=next(n for n in nt.nodes if n.type=='MIX_SHADER');mul=next(n for n in nt.nodes if n.type=='MATH');mul.inputs[1].default_value=max(0,min(1,alpha))

def context(towername,end):
 s=setup((0,1.7,.65),8.6);s.cycles.samples=6
 path=r/'assets/Data/meshes/TTTD/Towers'/towername;load(path,.012,shift=(0,-1.8,0),tower=True)
 n=NifFile(str(path));node=n.nodes.get('HTMuzzle1');assert node is not None
 start=(Matrix.Translation(Vector((0,-1.8,0)))@Matrix.Scale(.012,4)@matrix(node)).translation
 dest=Vector((0,end,.8));target(end)
 bpy.ops.object.light_add(type='POINT',location=start);light=bpy.context.object;light.data.shadow_soft_size=.35
 light.data.color=(1,.12,.015)
 return s,start,dest,light

def flame():
 s,start,dest,light=context('TTTD_Heavy.nif',3.35);direction=(dest-start).normalized();delta=dest-start
 flames=[sprite(f'FireTongue_{i}') for i in range(36)]
 sparks=[sprite(f'DetachedSpark_{i}','flash') for i in range(15)]
 for f in frames:
  t=f/FRAMES
  for i,ob in enumerate(flames):
   age=(t*2.4+i*.61803398875)%1
   spread=.10+.60*age;angle=i*2.399+age*3
   pos=start+delta*age+Vector((math.cos(angle)*spread,0,math.sin(angle)*spread+.24*age))
   size=(.25+.40*age)*(.75+.25*math.sin(i*1.4+f*.7))
   opacity=min(1,age*18)*(1-age)**.5*.75
   place(ob,pos,size,size*(1.6+.5*math.sin(i+f*.5)),direction+Vector((.30*math.sin(i+f),0,.7*age)),roll=.3*math.sin(i+f*.4),alpha=opacity)
  for i,ob in enumerate(sparks):
   age=(t*1.5+i*.4142)%1;pos=start+delta*age+Vector((.32*math.sin(i*5)*age,0,.25+.65*age))
   place(ob,pos,.035,.10,(0,0,1),alpha=(1-age)*.75)
  light.location=start+delta*.35;light.data.energy=55+18*math.sin(f*1.2)
  save(s,'FLAME',f)

def frost():
 s,start,dest,light=context('TTTD_LongRange.nif',5.4);light.data.color=(.12,.65,1)
 charge=[sprite(f'Gather_{i}','charge') for i in range(18)];core=sprite('MuzzleEnergyCore','charge')
 projectile=load(olddata/'meshes/TTTD/TTTD_IceLance_CP026.nif',.018);init={o:o.matrix_world.copy() for o in projectile};direction=(dest-start).normalized();rotation=direction.to_track_quat('Y','Z').to_matrix().to_4x4()
 for f in frames:
  if f<20:
   p=f/20
   for i,ob in enumerate(charge):
    phase=(i/18+p*.8)%1;rad=.75*(1-phase)+.035;a=i*2.399+p*5
    pos=start+Vector((math.cos(a)*rad,-.1*rad,math.sin(a)*rad));place(ob,pos,.06+.05*phase,.07+.08*phase,alpha=.5+.4*p)
   place(core,start,.12+.44*p*p,.12+.44*p*p,alpha=.4+.6*p)
   light.location=start;light.data.energy=12+110*p*p
  else:
   for ob in charge:ob.hide_render=True
   pulse=max(0,1-(f-20)/4);place(core,start,.7+.5*(1-pulse),.7+.5*(1-pulse),alpha=pulse)
   light.data.energy=110*pulse;light.location=start
  u=max(0,min(1,(f-20)/23))
  for ob in projectile:
   ob.hide_render=f<20 or f>=44;ob.matrix_world=Matrix.Translation(start+(dest-start)*u)@rotation@init[ob]
  save(s,'FROST',f)

def mortar():
 s,start,dest,light=context('TTTD_Howitzer.nif',5.4)
 center=Vector((0,2.0,1.45));s.camera.location=center+Vector((7,-5,4));s.camera.rotation_euler=(center-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=10
 # No sphere and no mesh tail: an irregular cluster of small fire tongues.
 flames=[sprite(f'BurningShell_{i}') for i in range(7)]
 trail=[sprite(f'SeparateTrail_{i}','charge',(1,.24,.015)) for i in range(12)]
 curve=bpy.data.curves.new('IndependentBallisticHistory','CURVE');curve.dimensions='3D';curve.bevel_depth=.017;curve.bevel_resolution=2
 spline=curve.splines.new('POLY');spline.points.add(31);trail_ob=bpy.data.objects.new('Detached fading trajectory',curve);bpy.context.collection.objects.link(trail_ob)
 mat=bpy.data.materials.new('Soft faint ballistic history');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();transparent=nt.nodes.new('ShaderNodeBsdfTransparent');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.40,.09,1);em.inputs[1].default_value=.9;mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.24;nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);dest_node=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(mix.outputs[0],dest_node.inputs[0]);curve.materials.append(mat)
 flash=sprite('MortarMuzzleFlash','flash');eject=[sprite(f'MuzzleFire_{i}') for i in range(7)]
 def path(t):return start+(dest-start)*t+Vector((0,0,2.15*4*t*(1-t)))
 for f in frames:
  u=max(0,min(1,(f-5)/37));pos=path(u);fired=f>=5 and f<43
  trail_ob.hide_render=u<.07 or f>=47
  lo=max(0,u-.42);hi=max(lo,u-.05)
  for j,point in enumerate(spline.points):
   q=j/31;v=path(lo+(hi-lo)*q);point.co=(*v,1);point.radius=.12+.88*q
  for i,ob in enumerate(flames):
   a=i*2.399+f*.35;offset=Vector((math.cos(a)*.07,.035*math.sin(a*2),math.sin(a)*.07))
   size=.16+.055*math.sin(i+f*.9)
   place(ob,pos+offset,size,size*(1.6+.35*math.sin(f+i)),(math.sin(i)*.3,0,1),roll=.3*math.sin(i+f),alpha=.9 if fired else 0)
  for i,ob in enumerate(trail):
   age=(i+1)/12*.32;t=u-.045-age
   visible=t>0 and f>=5 and f<47
   location=path(max(0,t))+Vector((.02*math.sin(i*2),0,.035*math.sin(i*3)))
   opacity=.32*(1-age/.36) if visible else 0
   size=.075+.09*age
   place(ob,location,size,size,alpha=opacity)
  pulse=max(0,1-abs(f-5)/4) if f<10 else 0
  place(flash,start,.55+.8*(1-pulse),.55+.8*(1-pulse),alpha=pulse)
  for i,ob in enumerate(eject):
   d=(f-4)/7;v=max(0,d);angle=i*2.399
   point=start+Vector((math.cos(angle)*v*.18,v*.12,math.sin(angle)*v*.18))
   place(ob,point,.12+v*.15,.30+v*.35,(0,.5,1),roll=i,alpha=max(0,1-v)*pulse)
  light.location=start if pulse>0 else pos;light.data.energy=170*pulse+(18 if fired else 0)
  save(s,'MORTAR',f)

mode=next(x for x in ['FLAME','FROST','MORTAR'] if x in sys.argv)
frames=[5,15,27,37] if '--sample' in sys.argv else range(FRAMES)
{'FLAME':flame,'FROST':frost,'MORTAR':mortar}[mode]()
print('CP026_REVIEW_C_COMPLETE',mode)
