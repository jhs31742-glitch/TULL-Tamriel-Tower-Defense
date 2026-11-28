from pathlib import Path
import sys,struct,hashlib,json,shutil,re,io
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (e/'INSTALLED_PRE_HASHES.json').exists():
 (e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()},indent=2));p=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(p/k):sha(p/k) for k in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2))
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
src=r/'assets/Data/meshes/TTTD/CP031/Flame.nif';raw=src.read_bytes();head,size_offset,blocks,footer,types,indices=scope['parse'](raw);reports=[]
for i,b in enumerate(blocks):
 if types[indices[i]]!='BSEffectShaderProperty':continue
 extra=struct.unpack_from('<I',b,4)[0];start=12+4*extra+24;length=struct.unpack_from('<I',b,start)[0];texture=b[start+4:start+4+length].decode();at=start+4+length+20
 color=struct.unpack_from('<4f',b,at);gain=struct.unpack_from('<f',b,at+16)[0];graylen=struct.unpack_from('<I',b,at+24)[0];gray=b[at+28:at+28+graylen].decode()
 assert 0<=gain<=10 and all(0<=v<=2 for v in color),(i,color,gain)
 reports.append(dict(block=i,texture=texture,color=color,gain=gain,gradient=gray,at=at))
(e/'FLAME_SHADER_LAYOUT.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports,indent=2))
sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image
data=e/'CANDIDATE/Data';textures={};texture_report=[]
for row in reports:
 for key in ['texture','gradient']:
  old=row[key]
  if old in textures:continue
  relative=old.replace('\\','/').lower();source=e/'VANILLA_FLAME_TEXTURES'/relative;assert source.exists(),source
  name=source.name;destrel='textures/TTTD/CP038/'+name;dst=data/destrel;dst.parent.mkdir(parents=True,exist_ok=True);im=Image.open(source).convert('RGBA');before=im.copy()
  # Raise coverage while keeping zero-alpha texels empty and preserving the flipbook layout.
  alpha=im.getchannel('A');im.putalpha(alpha.point(lambda v:round(255*(1-(1-v/255)**1.65))))
  chunks=[];first=None;mips=0;current=im
  while True:
   out=io.BytesIO();current.save(out,format='DDS',pixel_format='DXT5');b=out.getvalue();first=first or b[:128];chunks.append(b[128:]);mips+=1
   if current.size==(1,1):break
   current=current.resize((max(1,current.width//2),max(1,current.height//2)),Image.Resampling.LANCZOS)
  h=bytearray(first);struct.pack_into('<I',h,8,struct.unpack_from('<I',h,8)[0]|0x20000);struct.pack_into('<I',h,28,mips);struct.pack_into('<I',h,108,0x401008);dst.write_bytes(bytes(h)+b''.join(chunks));textures[old]=destrel.replace('/','\\');texture_report.append(dict(source=str(source),output=destrel,size=im.size,mips=mips,alphaBefore=sum(before.getchannel('A').getdata())/(im.width*im.height),alphaAfter=sum(im.getchannel('A').getdata())/(im.width*im.height),sha256=sha(dst)))
changed=[]
for row in reports:
 i=row['block'];b=bytearray(blocks[i]);struct.pack_into('<f',b,row['at']+16,row['gain']*2)
 for old in [row['texture'],row['gradient']]:
  token=old.encode();at=b.find(token);assert at>=4 and struct.unpack_from('<I',b,at-4)[0]==len(token)
  new=textures[old].encode();b=b[:at-4]+struct.pack('<I',len(new))+new+b[at+len(token):]
 blocks[i]=bytes(b);changed.append(i)
for i,b in enumerate(blocks):struct.pack_into('<I',head,size_offset+i*4,len(b))
candidate=bytes(head)+b''.join(blocks)+footer;check=scope['parse'](candidate);original=scope['parse'](raw)
assert check[3:]==original[3:]
assert all(a==b for i,(a,b) in enumerate(zip(original[2],check[2])) if i not in changed)
dst=data/'meshes/TTTD/CP031/Flame.nif';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(candidate)
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
a=NifFile(str(src));b=NifFile(str(dst));assert len(a.shapes)==len(b.shapes)
for x,y in zip(a.shapes,b.shapes):assert (x.name,x.verts,x.tris,x.uvs)==(y.name,y.verts,y.tris,y.uvs)
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(dict(changedShaderBlocks=changed,otherBlocks='byte-identical',blockTypesAndFooter='identical',geometry='identical',textures=texture_report,sha256=sha(dst)),indent=2))
ops=[dict(formid=f'{0x84D+i:06X}:TULL Tamriel Tower Defense.esp',field_path='Model.File',value='TTTD\\CP031\\Beam.nif') for i in range(3)]
ops.append(dict(formid='00080D:TULL Tamriel Tower Defense.esp',field_path='Model.File',value='TTTD\\CP031\\Meteor.nif'))
(e/'MODEL_LINK_OPS.json').write_text(json.dumps(ops,indent=2));print('FLAME_RAW_BLOCK_PATCH_PASS',changed,'PRIVATE_TEXTURES',len(texture_report))
