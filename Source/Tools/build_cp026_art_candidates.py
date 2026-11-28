"""New, isolated SSE geometry assets. No production/installed files are changed.
Shaders use tiny authored DDS files; no inherited particle/behavior/controller graph.
"""
from pathlib import Path
import sys,math,struct,json,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import ShaderFlags1,ShaderFlags2,TransformBuf
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP026_NATIVE_VFX';data=e/'ART_CANDIDATE/Data';mesh=data/'meshes/TTTD';tex=data/'textures/TTTD/CP026'
mesh.mkdir(parents=True,exist_ok=True);tex.mkdir(parents=True,exist_ok=True)
def dds(name,w,h,pixel):
 values=[124,0x100F,h,w,w*4,0,0]+[0]*11+[32,0x41,0,32,255,65280,16711680,4278190080]+[0x1000,0,0,0,0]
 payload=bytes(c for y in range(h) for x in range(w) for c in pixel(x,y,w,h))
 (tex/name).write_bytes(b'DDS '+struct.pack('<31I',*values)+payload)
dds('White.dds',4,4,lambda *p:(255,255,255,255))
dds('FlatNormal.dds',4,4,lambda *p:(128,128,255,255))
dds('FlameRibbon.dds',64,128,lambda x,y,w,h:(255,255,255,int(255*math.sin(math.pi*x/(w-1))**1.8*math.sin(math.pi*(.02+.96*y/(h-1)))**.35)))
reports=[]
def new(name):
 n=NifFile();n.initialize('SKYRIMSE',str(mesh/name),'BSFadeNode',name[:-4]);n.root.flags=0xE;return n
def shape(n,name,vertices,triangles,color,alpha=1,soft=False,parent=None,uv_source=None):
 # Split triangles: native normals and a non-degenerate UV/tangent basis per face.
 v=[];t=[];uv=[];norm=[]
 for face in triangles:
  a,b,c=[vertices[i] for i in face];u=[b[i]-a[i] for i in range(3)];w=[c[i]-a[i] for i in range(3)]
  normal=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]);length=math.sqrt(sum(x*x for x in normal))
  if length<1e-7:continue
  t.append(tuple(range(len(v),len(v)+3)));v.extend((a,b,c));norm.extend([tuple(x/length for x in normal)]*3);uv.extend([uv_source[i] for i in face] if uv_source else ((0,0),(1,0),(.5,1)))
 sh=n.createShapeFromData(name,v,t,uv,norm,parent=parent or n.root);sh.flags=0xE
 sh.set_texture('Diffuse','textures/TTTD/CP026/'+('FlameRibbon.dds' if soft else 'White.dds'))
 sh.set_texture('Glow',r'textures\TTTD\CP026\White.dds');sh.set_texture('Normal',r'textures\TTTD\CP026\FlatNormal.dds')
 p=sh.shader.properties;p.Shader_Type=2;p.Shader_Flags_1=int(ShaderFlags1.OWN_EMIT|ShaderFlags1.ZBUFFER_TEST)
 p.Shader_Flags_2=int(ShaderFlags2.GLOW_MAP|ShaderFlags2.DOUBLE_SIDED|ShaderFlags2.ZBUFFER_WRITE)
 p.Emissive_Color=(*color,1);p.Emissive_Mult=2.2;p.Spec_Str=0;p.Glossiness=1;p.Alpha=alpha;sh.save_shader_attributes()
 if alpha<1 or soft:sh.has_alpha_property=True;sh.alpha_property.properties.flags=4845;sh.alpha_property.properties.threshold=0;sh.save_alpha_property()
 return sh
def ellipsoid(n,name,center,radii,color,alpha=1,parent=None,rings=8,segs=16):
 v=[];t=[]
 for j in range(rings+1):
  a=math.pi*j/rings
  for i in range(segs):
   b=math.tau*i/segs;v.append((center[0]+radii[0]*math.sin(a)*math.cos(b),center[1]+radii[1]*math.cos(a),center[2]+radii[2]*math.sin(a)*math.sin(b)))
 for j in range(rings):
  for i in range(segs):
   a=j*segs+i;b=j*segs+(i+1)%segs;c=a+segs;d=b+segs
   if j:t.append((a,b,c))
   if j<rings-1:t.append((b,d,c))
 return shape(n,name,v,t,color,alpha,parent=parent)
def tube(n,name,points,radius,color,alpha=1,parent=None):
 v=[];t=[];segs=6
 for j,point in enumerate(points):
  p0=points[max(0,j-1)];p1=points[min(len(points)-1,j+1)];direction=[p1[k]-p0[k] for k in range(3)];length=math.sqrt(sum(x*x for x in direction));direction=[x/length for x in direction]
  ref=(1,0,0) if abs(direction[2])>.9 else (0,0,1)
  normal=(direction[1]*ref[2]-direction[2]*ref[1],direction[2]*ref[0]-direction[0]*ref[2],direction[0]*ref[1]-direction[1]*ref[0]);length=math.sqrt(sum(x*x for x in normal));normal=[x/length for x in normal]
  side=(direction[1]*normal[2]-direction[2]*normal[1],direction[2]*normal[0]-direction[0]*normal[2],direction[0]*normal[1]-direction[1]*normal[0])
  for i in range(segs):a=i*math.tau/segs;v.append(tuple(point[k]+radius*(math.cos(a)*normal[k]+math.sin(a)*side[k]) for k in range(3)))
 for j in range(len(points)-1):
  for i in range(segs):a=j*segs+i;b=j*segs+(i+1)%segs;t.extend(((a,b,a+segs),(b,b+segs,a+segs)))
 return shape(n,name,v,t,color,alpha,parent=parent)
def finish(n,name):
 n.save();read=NifFile(str(mesh/name));assert read.shapes
 assert all(len(s.verts)>0 and len(s.tris)>0 for s in read.shapes)
 reports.append({'file':name,'shapes':len(read.shapes),'triangles':sum(len(s.tris) for s in read.shapes),'sha256':hashlib.sha256((mesh/name).read_bytes()).hexdigest(),'runtime':'NOT_RUN','approval':'PENDING'})
# Rapid: hot core, longer amber envelope. No muzzle texture reused.
name='TTTD_RapidRound_CP026.nif';n=new(name)
ellipsoid(n,'Rapid_AmberEnvelope',(0,0,0),(1.8,52,1.8),(1,.26,.025),.5)
ellipsoid(n,'Rapid_WhiteCore',(0,8,0),(.65,26,.65),(1,.88,.48));finish(n,name)
# Cold lance: faceted crystalline body plus a white central spine.
name='TTTD_IceLance_CP026.nif';n=new(name)
v=[(0,54,0),(3,6,0),(0,4,3),(-3,6,0),(0,4,-3),(0,-32,0)]
shape(n,'Ice_Crystal',v,[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],(.12,.65,1),.85)
ellipsoid(n,'Ice_WhiteSpine',(0,0,0),(.8,39,.8),(.7,.95,1));finish(n,name)
# Mortar: visible round orange shell, white-hot center and a short tapered wake.
name='TTTD_MortarOrb_CP026.nif';n=new(name)
ellipsoid(n,'Mortar_OrangeShell',(0,0,0),(10,11,10),(1,.17,.012),.55)
ellipsoid(n,'Mortar_HotCore',(0,0,0),(5.4,6.4,5.4),(1,.8,.28))
ellipsoid(n,'Mortar_Wake',(0,-22,0),(3,24,3),(1,.2,.015),.3);finish(n,name)
# Flame: layered, tapering wavy tongues on a dedicated transform axis.
name='TTTD_FlameJet_CP026.nif';n=new(name);axis=n.add_node('TTTD_FlameAxis',TransformBuf(),n.root)
for k in range(9):
 angle=k*math.tau/9;v=[];tris=[];length=270+42*math.sin(k*2.7)
 for j in range(17):
  f=j/16;y=length*f;spread=math.sin(math.pi*f)**.55*(5+29*f);bend=math.sin(f*13+k*1.3)*9*f
  for sign in [-1,1]:v.append((math.cos(angle)*(bend+sign*spread),y,math.sin(angle)*(bend+sign*spread)))
 for j in range(16):a=j*2;tris.extend(((a,a+1,a+2),(a+1,a+3,a+2)))
 shape(n,'Flame_Tongue_'+str(k),v,tris,(1,.18+.023*k,.012),.30 if k>2 else .62,True,axis,[(i,j/16) for j in range(17) for i in [0,1]])
ellipsoid(n,'Flame_PaleRoot',(0,25,0),(4.5,30,4.5),(1,.78,.3),.55,parent=axis);finish(n,name)
# Compact startup charge -- finite overlay, no imported cast animation.
name='TTTD_FrostCharge_CP026.nif';n=new(name);ellipsoid(n,'Charge_Core',(0,0,0),(5,5,5),(.25,.8,1),.55);finish(n,name)
# Red maintenance: segmented technical bands + rising surface filaments.
name='TTTD_MaintenanceFlow_CP026.nif';n=new(name)
for band in range(3):
 node=n.add_node('TTTD_BuffFlow_'+str(band),TransformBuf(),n.root)
 for arc in range(6):
  points=[]
  for j in range(17):
   a=(arc/6+j/110)*math.tau;z=8+band*25;radius=43 if band==0 else 34
   points.append((math.cos(a)*radius,math.sin(a)*radius,z))
  tube(n,f'Buff_Band_{band}_{arc}',points,.55,(1,.018,.008),.5,node)
for k in range(12):
 a=k*math.tau/12;points=[]
 for j in range(14):
  f=j/13;radius=42-15*f;angle=a+f*.38;points.append((radius*math.cos(angle),radius*math.sin(angle),10+70*f))
 tube(n,'Buff_Rising_'+str(k),points,.35,(1,.025,.008),.35)
finish(n,name)
(e/'NEW_ASSETS.json').write_text(json.dumps(reports,indent=2),encoding='utf-8');print(json.dumps(reports,indent=2))
