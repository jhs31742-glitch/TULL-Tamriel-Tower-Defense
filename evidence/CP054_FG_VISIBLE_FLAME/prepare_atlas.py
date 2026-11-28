from pathlib import Path
import sys,struct,io
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/video_deps');from PIL import Image
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP054_FG_VISIBLE_FLAME';im=Image.open(r/'assets/Data/textures/TTTD/CP038/fxfireanim04loop.dds').convert('RGBA');stops=[(0,(45,3,0)),(.2,(150,20,1)),(.45,(255,76,3)),(.7,(255,174,20)),(.88,(255,232,90)),(1,(255,249,220))];lut=[]
for k in range(256):
 v=k/255
 for (a,ca),(b,cb) in zip(stops,stops[1:]):
  if a<=v<=b:t=(v-a)/(b-a);lut.append(tuple(round(ca[c]*(1-t)+cb[c]*t) for c in range(3)));break
out=Image.new('RGBA',im.size);out.putdata([(*lut[max(p[:3])],p[3]) for p in im.getdata()]);out.save(e/'FG_ATLAS_COLORED.png');chunks=[];first=None;count=0
while True:
 stream=io.BytesIO();out.save(stream,format='DDS',pixel_format='DXT5');raw=stream.getvalue();first=first or raw[:128];chunks.append(raw[128:]);count+=1
 if out.size==(1,1):break
 out=out.resize((max(1,out.width//2),max(1,out.height//2)),Image.Resampling.LANCZOS)
h=bytearray(first);struct.pack_into('<I',h,8,struct.unpack_from('<I',h,8)[0]|0x20000);struct.pack_into('<I',h,28,count);struct.pack_into('<I',h,108,0x401008);p=e/'CANDIDATE/Data/textures/TTTD/CP054/FG_FireFlipbook.dds';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(h)+b''.join(chunks))
p=r/'Source/Native/flame_surface.inl';s=p.read_text(encoding='utf-8').replace('fire,haze,palette','fire,haze').replace('CP038\\\\fxfireanim04loop.dds','CP054\\\\FG_FireFlipbook.dds').replace('||!texture(palette,"textures\\\\TTTD\\\\CP038\\\\gradflame01.dds")','')
s=s.replace('mat->greyscaleTexture=smoke?RE::NiPointer<RE::NiSourceTexture>{}:palette;mat->greyscaleTexturePath=smoke?"":palette->name;','mat->greyscaleTexture.reset();mat->greyscaleTexturePath="";').replace('kGrayscaleToPaletteColor,!smoke','kGrayscaleToPaletteColor,false');p.write_text(s,encoding='utf-8')
p=r/'Source/Native/engine_art_vfx.inl';s=p.read_text(encoding='utf-8').replace('alpha(mesh,sample.opacity);','alpha(mesh,sample.opacity>0?1.f:0.f);');p.write_text(s,encoding='utf-8')
print('Own colored 32-frame flame atlas generated; shader palette dependency removed')
