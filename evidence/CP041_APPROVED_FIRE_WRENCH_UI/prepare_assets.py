from pathlib import Path
import sys,struct,subprocess,json,hashlib,io
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;data=e/'CANDIDATE/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
reports=[]
for mode,rel in [('wrench','meshes/TTTD/Weapons/TTTD_Wrench.nif'),('flame','meshes/TTTD/CP031/Flame.nif')]:
 src=e/'ASSETS_BEFORE'/rel;tmp=e/f'SERIALIZED_{mode}.nif';subprocess.run([str(e/'AUTHOR_BUILD/Release/asset_author.exe'),str(src),str(tmp),mode],check=True)
 a=parse(src.read_bytes());b=parse(tmp.read_bytes());assert a[4:]==b[4:] and len(a[2])==len(b[2]);blocks=list(a[2]);changed=[]
 allowed={'BSLightingShaderProperty','BSShaderTextureSet'} if mode=='wrench' else {'NiFloatData','NiFloatInterpolator','NiParticleSystem','NiPSysCylinderEmitter','BSPSysSimpleColorModifier','BSPSysScaleModifier'}
 ignored=[];flame_ids={15,45,67,25,47,69,26,48,70,97,102,104,106}
 for i,(old,new) in enumerate(zip(a[2],b[2])):
  if old!=new:
   if mode=='flame' and i not in flame_ids:ignored.append((i,a[4][a[5][i]]));continue
   assert a[4][a[5][i]] in allowed,(mode,i,a[4][a[5][i]])
   if mode=='flame' and i==97:
    # The writer renumbers the string table. Preserve the original name/ref
    # bytes; this block changes ONLY its independently verified world flag.
    assert len(old)==len(new) and old[120]==1 and new[120]==0
    assert all(old[k]==new[k] for k in range(4,len(old)) if k!=120)
    patched=bytearray(old);patched[120]=0;new=bytes(patched)
   if mode=='flame' and i in [102,104,106]:new=old[:4]+new[4:]
   blocks[i]=new;changed.append(i)
 if mode=='flame':
  assert a[4][a[5][96]]=='NiPSysData' and struct.unpack_from('<H',blocks[96],4)[0]==26
  buf=bytearray(blocks[96]);struct.pack_into('<H',buf,4,128);blocks[96]=bytes(buf);changed.append(96)
  # A private low-opacity ash band supports F-G's light haze; the hot palette
  # stays intact. Standard alpha blending lets grey haze remain non-luminous.
  old=b'textures\\TTTD\\CP038\\gradflame01.dds';new=b'textures\\TTTD\\CP041\\FG_FireHazeGradient.dds';buf=blocks[98];at=buf.find(old);assert at>=4 and struct.unpack_from('<I',buf,at-4)[0]==len(old);blocks[98]=buf[:at-4]+struct.pack('<I',len(new))+new+buf[at+len(old):];changed.append(98)
  assert a[4][a[5][99]]=='NiAlphaProperty';buf=bytearray(blocks[99]);extra=struct.unpack_from('<I',buf,4)[0];offset=12+extra*4;flags=struct.unpack_from('<H',buf,offset)[0];assert flags==0x100d;struct.pack_into('<H',buf,offset,(flags&~(15<<5))|(7<<5));blocks[99]=bytes(buf);changed.append(99)
 header=bytearray(a[0])
 for i,buf in enumerate(blocks):struct.pack_into('<I',header,a[1]+i*4,len(buf))
 dst=data/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(bytes(header)+b''.join(blocks)+a[3]);c=parse(dst.read_bytes());assert c[3:]==a[3:];assert all(c[2][i]==a[2][i] for i in range(len(blocks)) if i not in changed)
 reports.append(dict(mode=mode,path=rel,blocks=len(blocks),changed=changed,types=[a[4][a[5][i]] for i in changed],discardedWriterChanges=ignored,otherBlocks='byte-identical',footerAndBlockTypes='identical',sha256=sha(dst)))
sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image
im=Image.new('RGBA',(16,16),(255,255,255,255));chunks=[];first=None;count=0
while True:
 stream=io.BytesIO();im.save(stream,format='DDS',pixel_format='DXT5');buf=stream.getvalue();first=first or buf[:128];chunks.append(buf[128:]);count+=1
 if im.size==(1,1):break
 im=im.resize((max(1,im.width//2),max(1,im.height//2)))
h=bytearray(first);struct.pack_into('<I',h,8,struct.unpack_from('<I',h,8)[0]|0x20000);struct.pack_into('<I',h,28,count);struct.pack_into('<I',h,108,0x401008);dst=data/'textures/TTTD/CP041/WrenchLineGlow.dds';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(bytes(h)+b''.join(chunks))
im=Image.open(r/'assets/Data/textures/TTTD/CP038/gradflame01.dds').convert('RGBA')
for y in range(im.height):
 for x in range(round(im.width*.3)):
  t=x/(im.width*.3);old=im.getpixel((x,y));grey=(48,45,41,round(12*(1-t)));blend=max(0,min(1,(t-.5)*2));im.putpixel((x,y),tuple(round(grey[k]*(1-blend)+old[k]*blend) for k in range(4)))
chunks=[];first=None;count=0
while True:
 stream=io.BytesIO();im.save(stream,format='DDS',pixel_format='DXT5');buf=stream.getvalue();first=first or buf[:128];chunks.append(buf[128:]);count+=1
 if im.size==(1,1):break
 im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
h=bytearray(first);struct.pack_into('<I',h,8,struct.unpack_from('<I',h,8)[0]|0x20000);struct.pack_into('<I',h,28,count);struct.pack_into('<I',h,108,0x401008);(data/'textures/TTTD/CP041/FG_FireHazeGradient.dds').write_bytes(bytes(h)+b''.join(chunks))
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
for rel in ['meshes/TTTD/Weapons/TTTD_Wrench.nif','meshes/TTTD/CP031/Flame.nif']:
 old=NifFile(str(e/'ASSETS_BEFORE'/rel));new=NifFile(str(data/rel));assert len(old.shapes)==len(new.shapes)
 for a,b in zip(old.shapes,new.shapes):assert a.name==b.name and a.verts==b.verts and a.tris==b.tris and a.uvs==b.uvs
 if 'Wrench' in rel:
  for s in new.shapes:
   p=s.shader.properties;enabled=any(k in s.name for k in ['Gold','Rune','Crystal'])
   if enabled:assert p.Shader_Type==2 and p.Emissive_Mult==1.5 and s.shader.textures['Glow'].endswith('WrenchLineGlow.dds')
 (e/'ASSET_VERIFICATION.json').write_text(json.dumps(reports,indent=2))
print('CP041_EXISTING_GRAPH_ASSETS_PASS',reports)
