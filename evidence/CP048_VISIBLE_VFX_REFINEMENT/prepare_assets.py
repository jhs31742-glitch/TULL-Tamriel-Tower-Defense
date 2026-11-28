from pathlib import Path
import sys,struct,json,math,io,hashlib
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP048_VISIBLE_VFX_REFINEMENT';data=e/'CANDIDATE/Data';sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image,ImageDraw,ImageFilter
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
a=parse((e/'MESHES_BEFORE/Flame.nif').read_bytes());blocks=list(a[2]);b=bytearray(blocks[0]);extra=struct.unpack_from('<I',b,4)[0];assert extra==2 and struct.unpack_from('<II',b,8)==(1,2);assert struct.unpack_from('<I',b,8+4*extra)[0]==3
# Keep BSX flags; disconnect the spell-only behavior graph and sequence manager.
b=bytearray(b[:4]+struct.pack('<I',1)+b[8:12]+b[16:]);struct.pack_into('<I',b,12,0xffffffff);blocks[0]=bytes(b)
# The particle system owns one autonomous emitter controller followed by its update controller.
b=bytearray(blocks[97]);extra=struct.unpack_from('<I',b,4)[0];assert struct.unpack_from('<I',b,8+extra*4)[0]==16;struct.pack_into('<I',b,8+extra*4,18);blocks[97]=bytes(b)
b=bytearray(blocks[18]);assert len(b)==38 and struct.unpack_from('<H',b,4)[0]==104;assert struct.unpack_from('<I',b,26)[0]==20 and struct.unpack_from('<I',b,34)[0]==21
struct.pack_into('<H',b,4,72);struct.pack_into('<f',b,10,0);struct.pack_into('<ff',b,14,0,5);struct.pack_into('<I',b,26,26);struct.pack_into('<I',b,34,27);blocks[18]=bytes(b)
assert struct.unpack_from('<f',blocks[26],0)[0]==180 and blocks[27][0]==1
h=bytearray(a[0]);
for i,b in enumerate(blocks):struct.pack_into('<I',h,a[1]+i*4,len(b))
p=data/'meshes/TTTD/CP031/Flame.nif';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(h)+b''.join(blocks)+a[3]);assert parse(p.read_bytes())[2]==blocks
assert [i for i in range(len(blocks)) if blocks[i]!=a[2][i]]==[0,18,97]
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
  for rad,alpha in [(110,28),(70,90),(35,220)]:d.ellipse((512-rad,512-rad,512+rad,512+rad),fill=(255,255,255,alpha))
  d.line((512,310,512,714),fill=(255,255,255,200),width=7);d.line((310,512,714,512),fill=(255,255,255,200),width=7)
 elif k in [1,2]:
  d.ellipse((80,80,944,944),outline=(255,255,255,230),width=9)
  for j in range(12):
   angle=j*math.tau/12;co,si=math.cos(angle),math.sin(angle);d.line((512+co*402,512+si*402,512+co*445,512+si*445),fill=(255,255,255,230),width=7)
  for start in range(0,360,90):d.arc((110,110,914,914),start+10,start+55,fill=(255,255,255,170),width=6)
 else:
  d.ellipse((110,110,914,914),outline=(255,255,255,180),width=28);im=im.filter(ImageFilter.GaussianBlur(20))
 im.save(e/f'Charge_{k}_Design.png');folded=im.transform((N,N),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC);dds(folded,data/f'textures/TTTD/CP048/Charge_{k}_Folded.dds')
report=dict(status='PASS',flameChangedBlocks=[0,18,97],flame='root behavior+manager disconnected; emitter direct float26=180 and bool27=true; standalone flag72; speed/life/cone/particle/geometry/shader unchanged',charge='4 procedural folded BC3 textures; Beam resource bytes/path unchanged',runtime='UNVERIFIED')
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
