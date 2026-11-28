"""Deterministic, project-owned engineering marks; no copied POT rune artwork.
The SVG is the editable source; the DDS is its raster atlas for the NIF.
"""
from pathlib import Path
import sys,math,struct,io,json,hashlib
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw
e=Path(__file__).parent;tex=e/'AURA_REVIEW/Data/textures/TTTD/CP030';path=tex/'AuraGlyph.dds'
before=Image.open(path);width,height=before.size
im=Image.new('RGBA',(width,height),(255,255,255,0));draw=ImageDraw.Draw(im);svg=[]
def line(points,w=3):
 draw.line(points,fill=(255,255,255,255),width=w,joint='curve');svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="white" stroke-width="{w}"/>')
def circle(cx,cy,r,w=3):
 draw.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(255,255,255,255),width=w);svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="white" stroke-width="{w}"/>')
# A repeated vertical circuit atlas: open gears, piston/capacitor tracks and
# upward chevrons. These are geometric machine marks, not alphabetic runes.
spacing=height/8;unit=min(width/4*.32,spacing*.34);stroke=max(2,round(unit*.11))
# The original geometry samples four separate quarter-width UV lanes.
for lane in range(4):
 cx=width*(lane+.5)/4
 for i in range(8):
  cy=spacing*(i+.5);r=unit*.65;kind=(i+lane)%3
  if kind==0:
   circle(cx,cy,r,stroke);circle(cx,cy,r*.34,stroke)
   for k in range(8):
    a=k*math.tau/8;line([(cx+math.cos(a)*r,cy+math.sin(a)*r),(cx+math.cos(a)*r*1.3,cy+math.sin(a)*r*1.3)],stroke)
  elif kind==1:
   line([(cx-unit,cy+unit*.55),(cx-unit,cy-unit*.4),(cx-unit*.3,cy-unit*.4),(cx-unit*.3,cy-unit)],stroke)
   line([(cx+unit,cy+unit*.55),(cx+unit,cy-unit*.4),(cx+unit*.3,cy-unit*.4),(cx+unit*.3,cy-unit)],stroke)
   line([(cx-unit*.35,cy+unit*.25),(cx+unit*.35,cy+unit*.25)],stroke);line([(cx-unit*.35,cy+unit*.6),(cx+unit*.35,cy+unit*.6)],stroke)
  else:
   for dy in [-unit*.45,unit*.25]:line([(cx-unit*.8,cy+dy+unit*.35),(cx,cy+dy-unit*.35),(cx+unit*.8,cy+dy+unit*.35)],stroke)
   line([(cx,cy+unit*.9),(cx,cy+unit*.45)],stroke)
(e/'AURA_REVIEW/TTTD_Engineering_Flow.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'+''.join(svg)+'</svg>')
chunks=[];head=None;count=0
while True:
 buf=io.BytesIO();im.save(buf,format='DDS',pixel_format='DXT5');raw=buf.getvalue();head=head or raw[:128];chunks.append(raw[128:]);count+=1
 if im.size==(1,1):break
 im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
head=bytearray(head);struct.pack_into('<I',head,8,struct.unpack_from('<I',head,8)[0]|0x20000);struct.pack_into('<I',head,28,count);struct.pack_into('<I',head,108,0x401008);path.write_bytes(head+b''.join(chunks))
# Enlarge the authored root, which also enlarges its animated rise span. All
# controllers and local glyph motion remain the donor's original working graph.
scope={};exec(Path('G:/SkyrimDev/TTTD/Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
nif=e/'AURA_REVIEW/Data/meshes/TTTD/CP030_MaintenanceAura.nif';raw=nif.read_bytes();h,offset,blocks,tail,types,indices=scope['parse'](raw)
root=bytearray(blocks[0]);extra=struct.unpack_from('<I',root,4)[0];scale_offset=64+extra*4;old_scale=struct.unpack_from('<f',root,scale_offset)[0];assert .99<old_scale<1.01 or 1.69<old_scale<1.71
struct.pack_into('<f',root,scale_offset,1.7);blocks[0]=bytes(root);nif.write_bytes(bytes(h)+b''.join(blocks)+tail)
report={'atlasSize':[width,height],'SVG':'TTTD_Engineering_Flow.svg','art':'original geometric gear/circuit/chevron atlas; no POT glyph pixels','mips':count,'rootScaleBefore':old_scale,'rootScaleAfter':1.7,'riseSpan':'1.7x donor motion','DDSsha256':hashlib.sha256(path.read_bytes()).hexdigest()}
(e/'AURA_REVIEW/CUSTOM_ART.json').write_text(json.dumps(report,indent=2));print(report)
