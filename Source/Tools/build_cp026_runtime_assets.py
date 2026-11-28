"""Approved art -> controller-free runtime prototypes; production assets only after backup."""
from pathlib import Path
import sys,math,struct,json,hashlib,io,shutil
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image
base=Path('G:/SkyrimDev/TTTD/Source/Tools/build_cp026_art_candidates.py').read_text(encoding='utf-8')
exec(base.split('# Rapid:')[0])
e=r/'evidence/CP026_IMPLEMENTATION';data=r/'assets/Data';mesh=data/'meshes/TTTD';tex=data/'textures/TTTD/CP026'
tex.mkdir(parents=True,exist_ok=True);reports=[]
def new(name):
 n=NifFile();n.initialize('SKYRIMSE',str(mesh/name),'NiNode',name[:-4]);n.root.flags=0x8000E;return n
def bc3(path):
 im=Image.open(path).convert('RGBA');chunks=[];first=None;count=0
 while True:
  out=io.BytesIO();im.save(out,format='DDS',pixel_format='DXT5');raw=out.getvalue();first=first or raw[:128];chunks.append(raw[128:]);count+=1
  if im.size==(1,1):break
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
 header=bytearray(first);struct.pack_into('<I',header,8,struct.unpack_from('<I',header,8)[0]|0x20000);struct.pack_into('<I',header,28,count);struct.pack_into('<I',header,108,0x401008)
 path.write_bytes(header+b''.join(chunks))
for f in (r/'evidence/CP026_NATIVE_VFX/ART_CANDIDATE_C/Data/textures/TTTD/CP026').glob('*.dds'):shutil.copy2(f,tex/f.name)
dds('White.dds',4,4,lambda *p:(255,255,255,255));dds('FlatNormal.dds',4,4,lambda *p:(128,128,255,255))
dds('NeutralGlow.dds',128,128,lambda x,y,w,h:(255,255,255,int(255*max(0,1-math.hypot(2*x/(w-1)-1,2*y/(h-1)-1))**1.7)))
dds('Smoke.dds',128,128,lambda x,y,w,h:(92,78,64,int(190*max(0,1-math.hypot(2*x/(w-1)-1,2*y/(h-1)-1))**1.6*(.65+.2*math.sin(x*.19+y*.21)+.15*math.sin(x*.41-y*.31)))))
dds('MaintenanceFlow.dds',128,128,lambda x,y,w,h:(255,255,255,int(255*max(0,min(1,.42+.26*math.sin(y*.13+math.sin(x*.1)*2)+.22*math.sin(x*.2+y*.19))))))
def card(name,texture,color,alpha):
 n=new(name);s=shape(n,name[:-4],[(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)],[(0,1,2),(0,2,3)],color,alpha,True,uv_source=[(0,0),(1,0),(1,1),(0,1)])
 s.set_texture('Diffuse','textures/TTTD/CP026/'+texture);p=s.shader.properties;p.Shader_Flags_2=int(ShaderFlags2.GLOW_MAP|ShaderFlags2.DOUBLE_SIDED);p.Emissive_Mult=2 if texture!='Smoke.dds' else .15;s.save_shader_attributes();finish(n,name)
card('CP026_Fire.nif','FireRibbon_C.dds',(1,1,1),.85)
card('CP026_ColdCharge.nif','NeutralGlow.dds',(.28,.8,1),.9)
card('CP026_WarmCharge.nif','NeutralGlow.dds',(1,.44,.04),.9)
card('CP026_Muzzle.nif','MuzzleRibbon_C.dds',(1,1,1),.9)
card('CP026_Smoke.nif','Smoke.dds',(.3,.25,.2),.45)
for source,name in [(r/'evidence/CP026_NATIVE_VFX/ART_CANDIDATE/Data/meshes/TTTD/TTTD_RapidRound_CP026.nif','CP026_Rapid.nif'),(r/'evidence/CP026_NATIVE_VFX/ART_CANDIDATE/Data/meshes/TTTD/TTTD_IceLance_CP026.nif','CP026_Ice.nif'),(r/'evidence/CP026_NATIVE_VFX/ART_CANDIDATE_E/Data/meshes/TTTD/TTTD_MeteorCore_E.nif','CP026_Meteor.nif')]:
 old=NifFile(str(source));n=new(name)
 for sh in old.shapes:
  c=n.createShapeFromData(sh.name,sh.verts,sh.tris,sh.uvs,sh.normals,parent=n.root);c.flags=sh.flags
  p=c.shader.properties;sourcep=sh.shader.properties
  for key in ['Shader_Type','Shader_Flags_1','Shader_Flags_2','Emissive_Color','Emissive_Mult','Spec_Str','Glossiness','Alpha']:setattr(p,key,getattr(sourcep,key))
  for slot,path in sh.shader.textures.items():
   if path:c.set_texture(slot,path)
  c.save_shader_attributes()
  if sh.has_alpha_property:c.has_alpha_property=True;c.alpha_property.properties.flags=sh.alpha_property.properties.flags;c.alpha_property.properties.threshold=sh.alpha_property.properties.threshold;c.save_alpha_property()
 finish(n,name)
# Keep the engine projectile loader on the CP025 model that actually loaded in the
# user's log. The new independent presentation hides that transport mesh per instance.
shutil.copy2(e/'DATA_BEFORE/meshes/TTTD/TTTD_Bullet.nif',mesh/'CP026_Transport.nif')
shutil.copy2(r/'evidence/CP026_NATIVE_VFX/VANILLA_EXPLOSION/meshes/magic/fireballexp01.nif',mesh/'CP026_VanillaFireballExplosion.nif')
for f in tex.glob('*.dds'):bc3(f)
(e/'NEW_ASSETS.json').write_text(json.dumps(reports,indent=2),encoding='utf-8');print('RUNTIME_ASSETS',len(reports),'BC3_FULL_MIPS',len(list(tex.glob('*.dds'))))
