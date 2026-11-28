from pathlib import Path
import sys,struct,math,io
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data';sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image,ImageDraw,ImageFilter
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
# Ring artwork is procedural vector geometry, prewarped to the proven unchanged Beam UVs.
N=1024;donor=parse((e/'MESHES_BEFORE/Beam.nif').read_bytes())[2][3];radii=[struct.unpack_from('<f',donor,116+row*17*28)[0] for row in range(65)];maximum=max(radii);mesh=[]
for u in range(64):
 for v in range(16):
  def point(row,angle):return (N*(.5+.5*radii[row]/maximum*math.cos(angle*math.tau/16)),N*(1-row/64))
  mesh.append(((u*16,v*64,(u+1)*16,(v+1)*64),point(u,v)+point(u,v+1)+point(u+1,v+1)+point(u+1,v)))
def dds(im,p):
 chunks=[];header=None;count=0
 while True:
  s=io.BytesIO();im.save(s,format='DDS',pixel_format='DXT5');b=s.getvalue();header=header or b[:128];chunks.append(b[128:]);count+=1
  if im.size==(1,1):break
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
 header=bytearray(header);struct.pack_into('<I',header,8,struct.unpack_from('<I',header,8)[0]|0x20000);struct.pack_into('<I',header,28,count);struct.pack_into('<I',header,108,0x401008);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(header)+b''.join(chunks))
for k in range(4):
 im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im)
 if k==0:
  for rad,alpha in [(410,18),(330,38),(250,90),(155,180),(85,255)]:d.ellipse((512-rad,512-rad,512+rad,512+rad),fill=(255,255,255,alpha))
  im=im.filter(ImageFilter.GaussianBlur(12))
 elif k in [1,2]:
  d.ellipse((80,80,944,944),outline=(255,255,255,230),width=9)
  for j in range(12):
   angle=j*math.tau/12;co,si=math.cos(angle),math.sin(angle);d.line((512+co*402,512+si*402,512+co*445,512+si*445),fill=(255,255,255,230),width=7)
  for start in range(0,360,90):d.arc((110,110,914,914),start+10,start+55,fill=(255,255,255,170),width=6)
 else:
  d.ellipse((110,110,914,914),outline=(255,255,255,180),width=28);im=im.filter(ImageFilter.GaussianBlur(20))
 im.save(e/f'Charge_{k}_Design.png');folded=im.transform((N,N),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC);dds(folded,data/f'textures/TTTD/CP051/Charge_{k}_Folded.dds')

print('CHARGE_FOLDED_CORE_GUIDE_TEXTURES_WRITTEN')
