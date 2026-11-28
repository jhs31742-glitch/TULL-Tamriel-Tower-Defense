from pathlib import Path
import sys,struct,math,json,hashlib,io
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data';sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image,ImageFilter
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse'];reports=[]
def write_nif(rel,a,blocks,detail):
 h=bytearray(a[0])
 for i,b in enumerate(blocks):struct.pack_into('<I',h,a[1]+4*i,len(b))
 p=data/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(h)+b''.join(blocks)+a[3]);changed=[i for i,b in enumerate(blocks) if b!=a[2][i]]
 reports.append(dict(path=rel,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),changedBlocks=changed,detail=detail))
rel='meshes/TTTD/CP031/Flame.nif';a=parse((e/'ASSETS_BEFORE'/rel).read_bytes());blocks=list(a[2]);disconnected=[]
addons={i for i,t in enumerate(a[5]) if a[4][t]=='BSValueNode'}
for i,t in enumerate(a[5]):
 if a[4][t] not in ['NiNode','BSFadeNode','BSValueNode']:continue
 b=blocks[i];extra=struct.unpack_from('<I',b,4)[0];at=72+extra*4;count=struct.unpack_from('<I',b,at)[0];children=list(struct.unpack_from('<'+'I'*count,b,at+4));kept=[x for x in children if x not in addons]
 if kept!=children:
  disconnected.extend(x for x in children if x in addons);blocks[i]=b[:at]+struct.pack('<I',len(kept))+b''.join(struct.pack('<I',x) for x in kept)+b[at+4+4*count:]
assert len(disconnected)==5,disconnected
old=b'textures\\TTTD\\CP041\\FG_FireHazeGradient.dds';new=b'textures\\TTTD\\CP038\\gradflame01.dds';b=blocks[98];at=b.index(old);assert struct.unpack_from('<I',b,at-4)[0]==len(old);blocks[98]=b[:at-4]+struct.pack('<I',len(new))+new+b[at+len(old):]
write_nif(rel,a,blocks,dict(primaryFireGradient='restored CP038 hot gradient; no haze substitution',externalAddonBranchesRemoved=sorted(disconnected),emitterAndControllerBlocks='byte-identical'))
# Embers XD's MPSFireBoltFire01 root already rotates local +Z to +Y.
# The old attachment's additional -90 X rotates that to -Z. Set attachment
# Z180: composed emission becomes -Y (behind projectile), and move it behind.
rel='meshes/TTTD/CP031/Meteor.nif';a=parse((e/'ASSETS_BEFORE'/rel).read_bytes());blocks=list(a[2]);assert a[4][a[5][87]]=='BSValueNode';b=bytearray(blocks[87]);extra=struct.unpack_from('<I',b,4)[0];base=16+4*extra
struct.pack_into('<fff',b,base,0,-27.567,0);struct.pack_into('<9f',b,base+12,-1,0,0,0,-1,0,0,0,1);blocks[87]=bytes(b)
private_paths=[]
for i,block in enumerate(blocks):
 for name in ['FXGlowSpotLinearAlpha.dds','FireWave01.dds','VaporTile01.dds','gradients\\GradFireExplosion.dds','gradients\\GradFireCloak01.dds']:
  old=('textures\\effects\\'+name).encode();new=('textures\\TTTD\\VFX\\effects\\'+name).encode()
  if old in block:
   at=block.index(old);assert struct.unpack_from('<I',block,at-4)[0]==len(old);assert (r/'assets/Data'/new.decode().replace('\\','/')).exists();block=block[:at-4]+struct.pack('<I',len(new))+new+block[at+len(old):];private_paths.append(new.decode())
 blocks[i]=block
write_nif(rel,a,blocks,dict(attachment=87,composedEmitterDirection='local -Y instead of -Z',offset='Y -27.567',directTextures='existing private TTTD vanilla copies',textureRemaps=private_paths))
# The neutral texture was already bundled, but occupied TOAM's shared namespace.
# Keep the established Beam model path/geometry while using a TTTD-only DDS path.
rel='meshes/TTTD/CP031/Beam.nif';a=parse((e/'ASSETS_BEFORE'/rel).read_bytes());blocks=list(a[2]);old=b'textures\\TOAM\\VFX\\Arcana_Beam_SoftStrip_Neutral.dds';new=b'textures\\TTTD\\CP046\\Beam_SoftStrip_Neutral.dds';count=0
for i,block in enumerate(blocks):
 if old in block:
  at=block.index(old);assert struct.unpack_from('<I',block,at-4)[0]==len(old);blocks[i]=block[:at-4]+struct.pack('<I',len(new))+new+block[at+len(old):];count+=1
assert count==4;write_nif(rel,a,blocks,dict(geometryNodesDescriptorsBounds='byte-identical',only='4 neutral DDS sized strings; model path unchanged'))
neutral=e/'ASSETS_BEFORE/textures/TOAM/VFX/Arcana_Beam_SoftStrip_Neutral.dds';p=data/new.decode().replace('\\','/');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(neutral.read_bytes());reports.append(dict(path=p.relative_to(data).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),detail='SHA-identical neutral DDS; private namespace'))
def dds(im,path):
 chunks=[];head=None;count=0
 while True:
  s=io.BytesIO();im.save(s,format='DDS',pixel_format='DXT5');b=s.getvalue();head=head or b[:128];chunks.append(b[128:]);count+=1
  if im.size==(1,1):break
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
 head=bytearray(head);struct.pack_into('<I',head,8,struct.unpack_from('<I',head,8)[0]|0x20000);struct.pack_into('<I',head,28,count);struct.pack_into('<I',head,108,0x401008);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(bytes(head)+b''.join(chunks))
# Original TOAM UV: U=length, V=circumference. Prewarp the image into that
# domain, preserving all model bytes and immutable GPU geometry/UV buffers.
donor=parse((e/'ASSETS_BEFORE/meshes/TTTD/CP031/Beam.nif').read_bytes())[2][3]
radii=[struct.unpack_from('<f',donor,116+row*17*28)[0] for row in range(65)];maximum=max(radii)
mesh=[];N=1024
for u in range(64):
 for v in range(16):
  def point(row,angle):return (N*(.5+.5*radii[row]/maximum*math.cos(angle*math.tau/16)),N*(1-row/64))
  mesh.append(((u*16,v*64,(u+1)*16,(v+1)*64),point(u,v)+point(u,v+1)+point(u+1,v+1)+point(u+1,v)))
for p in (r/'evidence/CP044_INSTALL_HOLOGRAM/TEXTURE_PNG').glob('*.png'):
 im=Image.open(p).convert('RGBA');variants=[(p.stem,im)]
 if p.stem.startswith('Blueprint_'):variants.append((p.stem+'_Glow',im.filter(ImageFilter.GaussianBlur(1.8))))
 for name,im in variants:
  folded=im.transform((N,N),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC);target=data/f'textures/TTTD/CP046/{name}_Folded.dds';dds(folded,target);reports.append(dict(path=target.relative_to(data).as_posix(),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),detail='prewarped for unchanged TOAM UV; BC3 full mip'))
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(dict(status='PASS',reports=reports),indent=2));print('HOT_FLAME/ADDON_SCOPE/MORTAR_COMPOSED_AXIS/TEN_FOLDED_TEXTURES_PASS')
