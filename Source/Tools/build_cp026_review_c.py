"""Fresh review-only sprite assets, separate from the rejected solid shapes."""
from pathlib import Path
import math,json
base=Path('G:/SkyrimDev/TTTD/Source/Tools/build_cp026_art_candidates.py').read_text(encoding='utf-8')
exec(base.split('# Rapid:')[0])
data=e/'ART_CANDIDATE_C/Data';mesh=data/'meshes/TTTD';tex=data/'textures/TTTD/CP026'
mesh.mkdir(parents=True,exist_ok=True);tex.mkdir(parents=True,exist_ok=True)
dds('White.dds',4,4,lambda *p:(255,255,255,255));dds('FlatNormal.dds',4,4,lambda *p:(128,128,255,255))

def fire(x,y,w,h):
 u=2*x/(w-1)-1;v=1-y/(h-1)
 bend=.18*math.sin(v*11)+.1*math.sin(v*24)
 radius=(.48*(1-v)**.6+.03)*(1+.22*math.sin(v*33))
 edge=max(0,1-abs(u-bend)/radius)
 noise=.7+.19*math.sin(x*.29+y*.21)+.11*math.sin(x*.7-y*.13)
 alpha=min(1,edge**1.1*math.sin(math.pi*max(.001,min(.999,v)))**.35*noise*1.7)
 hot=max(0,1-abs(u-bend)/(.18+.02))*(1-v)
 return (255,int(70+160*hot),int(5+80*hot),int(255*alpha))
dds('FireRibbon_C.dds',128,256,fire)
def glow(x,y,w,h):
 a=2*x/(w-1)-1;b=2*y/(h-1)-1;r=math.sqrt(a*a+b*b);alpha=max(0,1-r)**2
 return (140,220,255,int(255*alpha))
dds('ChargeRibbon_C.dds',128,128,glow)
def flash(x,y,w,h):
 a=2*x/(w-1)-1;b=2*y/(h-1)-1;r=math.sqrt(a*a+b*b);angle=math.atan2(b,a)
 reach=.6+.22*math.sin(7*angle)+.1*math.sin(13*angle)
 alpha=max(0,1-r/max(.1,reach))**.7
 return (255,180 if r<.18 else 88,90 if r<.12 else 9,int(255*alpha))
dds('MuzzleRibbon_C.dds',128,128,flash)
def card(filename,texture):
 n=new(filename);s=shape(n,filename[:-4],[(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)],[(0,1,2),(0,2,3)],(1,1,1),.9,True,uv_source=[(0,0),(1,0),(1,1),(0,1)])
 s.set_texture('Diffuse','textures/TTTD/CP026/'+texture)
 s.save_shader_attributes();finish(n,filename)
card('TTTD_FireParticle_C.nif','FireRibbon_C.dds')
card('TTTD_ChargeParticle_C.nif','ChargeRibbon_C.dds')
card('TTTD_MuzzleFlash_C.nif','MuzzleRibbon_C.dds')
(e/'NEW_ASSETS_C.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
print(json.dumps(reports,indent=2))
