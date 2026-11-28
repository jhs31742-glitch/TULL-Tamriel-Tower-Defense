"""Add small self-emissive cores independent of vanilla animation alpha controllers.
No lights; keep vanilla particle/controller blocks and the private DDS paths.
"""
from pathlib import Path
import sys,math,json
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import ShaderFlags1,ShaderFlags2
r=Path(r'G:\SkyrimDev\TTTD');base=r/'assets/Data/meshes/TTTD/VFX';reports=[]
def sphere(radius,rings=8,segs=16):
 v=[];uv=[];norm=[];tri=[]
 for j in range(rings+1):
  a=math.pi*j/rings
  for i in range(segs+1):
   b=math.tau*i/segs;p=(math.sin(a)*math.cos(b),math.cos(a),math.sin(a)*math.sin(b));norm.append(p);v.append(tuple(x*radius for x in p));uv.append((i/segs,j/rings))
 for j in range(rings):
  for i in range(segs):
   a=j*(segs+1)+i;b=a+segs+1
   if j:tri.append((a,a+1,b))
   if j<rings-1:tri.append((a+1,b+1,b))
 return v,tri,uv,norm
for name,color,radius in [('MortarOrb.nif',(1,.22,.035,1),12),('IceLance.nif',(.12,.58,1,1),4),('FrostCharge.nif',(.15,.65,1,1),3)]:
 f=base/name;n=NifFile(str(f));
 if any(sh.name=='TTTDVisibleCore' for sh in n.shapes):continue
 before=len(n.shapes);v,t,uv,norm=sphere(radius)
 if name=='IceLance.nif':v=[(x,y*7,z)for x,y,z in v]
 sh=n.createShapeFromData('TTTDVisibleCore',v,t,uv,norm,parent=n.root);sh.flags=0x8000E
 for slot in ['Diffuse','Glow']:sh.set_texture(slot,r'textures\TTTD\VFX\effects\FXWhite.dds')
 p=sh.shader.properties;p.Shader_Type=2;p.Shader_Flags_1=int(ShaderFlags1.OWN_EMIT|ShaderFlags1.ZBUFFER_TEST);p.Shader_Flags_2=int(ShaderFlags2.GLOW_MAP|ShaderFlags2.ZBUFFER_WRITE);p.Emissive_Color=color;p.Emissive_Mult=2;p.Spec_Str=.25;p.Glossiness=40;p.Alpha=1;sh.save_shader_attributes();n.save()
 read=NifFile(str(f));assert len(read.shapes)==before+1;reports.append({'file':name,'core_alpha':read.shapes[-1].shader.properties.Alpha,'triangles':len(t),'point_lights_added':0})
# Alpha-textured crossed ribbons remain visible if an external cast animation is absent.
f=base/'FlameSpray.nif';n=NifFile(str(f))
if not any(sh.name.startswith('TTTDFlameRibbon') for sh in n.shapes):
 for j in range(3):
  a=j*math.pi/3;c=math.cos(a);z=math.sin(a);v=[(-c,0,-z),(c,0,z),(24*c,220,24*z),(-24*c,220,-24*z)]
  sh=n.createShapeFromData('TTTDFlameRibbon'+str(j),v,[(0,1,2),(0,2,3)],[(0,1),(1,1),(1,0),(0,0)],[(0,0,1)]*4,parent=n.root);sh.flags=0x8000E
  for slot in ['Diffuse','Glow']:sh.set_texture(slot,r'textures\TTTD\VFX\effects\FireWave01.dds')
  p=sh.shader.properties;p.Shader_Type=2;p.Shader_Flags_1=int(ShaderFlags1.OWN_EMIT|ShaderFlags1.ZBUFFER_TEST);p.Shader_Flags_2=int(ShaderFlags2.GLOW_MAP|ShaderFlags2.DOUBLE_SIDED);p.Emissive_Color=(1,.25,.04,1);p.Emissive_Mult=2;p.Alpha=.35;p.Spec_Str=0;sh.save_shader_attributes();sh.has_alpha_property=True;sh.alpha_property.properties.flags=4845;sh.alpha_property.properties.threshold=0;sh.save_alpha_property()
 n.save()
reports.append({'file':'FlameSpray.nif','fallback':'3 crossed alpha-textured ribbons','point_lights_added':0})
(r/'evidence/CP019_EFFECTS_RAPID_WRENCH/VISIBLE_CORES.json').write_text(json.dumps(reports,indent=2));print(reports)
