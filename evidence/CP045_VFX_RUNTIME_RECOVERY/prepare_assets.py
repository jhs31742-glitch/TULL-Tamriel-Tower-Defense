from pathlib import Path
import struct,json,hashlib,sys,math
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data'
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
donor=parse((r/'assets/Data/meshes/TTTD/CP031/Beam.nif').read_bytes());reports=[]
paths=['meshes/TTTD/CP040/ChargeRing.nif']+[f'meshes/TTTD/CP044/Hologram_{k}.nif' for k in ['Rapid','Heavy','LongRange','Howitzer']]
for rel in paths:
 old=parse((r/'assets/Data'/rel).read_bytes());blocks=list(donor[2]);holo='Hologram_' in rel
 for k,i in enumerate([3,7,10,14]):
  src=donor[2][i];custom=old[2][i];buf=bytearray(src)
  assert src[100:116]==custom[100:116] and struct.unpack_from('<HHI',src,108)==(2048,1105,43228)
  # Original XYZ, bounds, descriptor, refs, normals, topology all stay exact.
  # Flatten the cylinder only AFTER the engine creates its instance, not in file.
  if holo:
   radius=max(abs(struct.unpack_from('<f',src,116+v*28)[0]) for v in range(1105))
   for v in range(1105):
    at=116+v*28;x,y,z=struct.unpack_from('<fff',src,at)
    struct.pack_into('<ee',buf,at+16,.5+x/(2*radius),1-y/512)
  assert buf[:116]==src[:116] and buf[116+1105*28:]==src[116+1105*28:]
  for v in range(1105):
   at=116+v*28;assert buf[at:at+16]==src[at:at+16] and buf[at+20:at+28]==src[at+20:at+28]
  blocks[i]=bytes(buf)
  if holo:blocks[[4,8,11,15][k]]=old[2][[4,8,11,15][k]]
 header=bytearray(donor[0])
 for i,b in enumerate(blocks):struct.pack_into('<I',header,donor[1]+4*i,len(b))
 p=data/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(header)+b''.join(blocks)+donor[3])
 reports.append(dict(path=rel,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),method='original TOAM XYZ/bounds/descriptor/topology exact; panel UV/shader only; charge entire file byte-identical to proven donor',rootCause='custom geometry load failure narrowed; exact engine rejection unconfirmed'))
# Native projectile path bypassed the ARTO-only strip suppression. Hide the
# two identified static streak shapes in the actual projectile asset as well.
rel='meshes/TTTD/CP031/Meteor.nif';old=parse((r/'assets/Data'/rel).read_bytes());blocks=list(old[2]);hidden=[]
for i in [77,84]:
 assert old[4][old[5][i]] in ['BSTriShape','NiTriShape']
 buf=bytearray(blocks[i]);extra=struct.unpack_from('<I',buf,4)[0];at=12+extra*4;flags=struct.unpack_from('<I',buf,at)[0]
 struct.pack_into('<I',buf,at,flags|1);blocks[i]=bytes(buf);hidden.append(i)
p=data/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(old[0])+b''.join(blocks)+old[3]);reports.append(dict(path=rel,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),hiddenStaticStrips=hidden,otherBlocks='byte-identical'))
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
for rel in paths:
 n=NifFile(str(data/rel));assert len(n.shapes)==4 and 'AS_BeamAxis' in n.nodes
 for s in n.shapes:
  assert len(s.verts)==1105 and len(s.tris)==2048
  for tex in s.shader.textures.values():
   if tex:assert (r/'assets/Data'/tex.replace('\\','/')).exists() or tex.startswith('textures\\TOAM\\'),tex
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(dict(status='PASS',reports=reports,game='NOT_LAUNCHED'),indent=2));print('SIX_ASSETS_RAW_PATCH_AND_STRUCTURE_PASS')
