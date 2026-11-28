from pathlib import Path
import sys,struct,subprocess,json,hashlib,io
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data';sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image,ImageFilter
texture_dir=data/'textures/TTTD/CP044';texture_dir.mkdir(parents=True,exist_ok=True)
def dds(im,path):
 chunks=[];head=None;count=0;im=im.convert('RGBA')
 while True:
  stream=io.BytesIO();im.save(stream,format='DDS',pixel_format='DXT5');b=stream.getvalue();head=head or b[:128];chunks.append(b[128:]);count+=1
  if im.size==(1,1):break
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
 head=bytearray(head);struct.pack_into('<I',head,8,struct.unpack_from('<I',head,8)[0]|0x20000);struct.pack_into('<I',head,28,count);struct.pack_into('<I',head,108,0x401008);path.write_bytes(bytes(head)+b''.join(chunks))
for p in (e/'TEXTURE_PNG').glob('*.png'):
 im=Image.open(p).convert('RGBA');dds(im,texture_dir/(p.stem+'.dds'))
 if p.stem.startswith('Blueprint_'):dds(im.filter(ImageFilter.GaussianBlur(1.8)),texture_dir/(p.stem+'_Glow.dds'))
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse'];src=r/'assets/Data/meshes/TTTD/CP031/Beam.nif';a=parse(src.read_bytes());reports=[]
for kind in ['Rapid','Heavy','LongRange','Howitzer']:
 temp=e/('SERIALIZED_'+kind+'.nif');subprocess.run([str(e/'AUTHOR_BUILD/Release/hologram_author.exe'),str(src),str(temp),kind],check=True);b=parse(temp.read_bytes());assert a[4:]==b[4:] and len(a[2])==len(b[2]);blocks=list(a[2]);changed=[]
 for i,(old,new) in enumerate(zip(a[2],b[2])):
  if old!=new:
   assert a[4][a[5][i]] in ['BSTriShape','BSEffectShaderProperty','NiAlphaProperty'],(i,a[4][a[5][i]])
   # Names are original string-table references, never writer-renumbered IDs.
   blocks[i]=old[:4]+new[4:];changed.append(i)
 header=bytearray(a[0])
 for i,buf in enumerate(blocks):struct.pack_into('<I',header,a[1]+4*i,len(buf))
 path=data/f'meshes/TTTD/CP044/Hologram_{kind}.nif';path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(bytes(header)+b''.join(blocks)+a[3]);c=parse(path.read_bytes());assert c[3:]==a[3:] and all(c[2][i]==a[2][i] for i in range(len(blocks)) if i not in changed);reports.append(dict(kind=kind,path=path.relative_to(data).as_posix(),changed=changed,originalGraphOtherBlocks='byte-identical',sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
for row in reports:
 n=NifFile(str(data/row['path']));assert len(n.shapes)==4 and 'AS_BeamAxis' in n.nodes
 for sh in n.shapes:
  assert len(sh.verts)==1105 and len(sh.tris)==2048
  for uv in sh.uvs:assert all(-.001<=v<=1.001 for v in uv)
  for path in sh.shader.textures.values():
   if path:assert (data/path.replace('\\','/')).exists(),path
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(dict(models=reports,textures=[dict(path=p.relative_to(data).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in texture_dir.glob('*.dds')]),indent=2));print('FOUR_PANEL_MODELS_AND_TEN_TEXTURES_VERIFIED')
