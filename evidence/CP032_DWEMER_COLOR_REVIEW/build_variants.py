from pathlib import Path
import sys,json,hashlib,struct,io,shutil
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD');old=r/'evidence/CP031_ARCANA_REPLACEMENT'
sys.path.insert(0,str(r/'.work/cp026_python'))
from PIL import Image,ImageStat
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
variants={'A_Original':old/'TEXTURE_OPTIONS/01_Original/Data/textures/TTTD','B_Bronze_Preserved':old/'TEXTURE_OPTIONS/02_Researcher_Bronze/Data/textures/TTTD'}
protected={str(p):sha(p) for folder in variants.values()for p in folder.iterdir()if p.is_file()}
for label,folder in variants.items():
 dest=e/'VARIANTS'/label/'Data/textures/TTTD';dest.mkdir(parents=True,exist_ok=True)
 for p in folder.iterdir():
  if p.is_file():shutil.copy2(p,dest/p.name);assert sha(dest/p.name)==sha(p)
new=e/'VARIANTS/C_Researcher_Patina/Data/textures/TTTD';new.mkdir(parents=True,exist_ok=True)
for name in ['DW_Atlas_n.dds','DW_Atlas_g.dds']:shutil.copy2(variants['A_Original']/name,new/name)
im=Image.open(variants['A_Original']/'DW_Atlas_d.dds').convert('RGBA');pixels=im.load();w,h=im.size
# Verified shared tower/wrench UV tiles. Keep the authored grain/contrast and alpha.
palette={(0,3):(95,98,86),(1,3):(147,132,96),(2,3):(32,38,39),(3,3):(75,65,53),
         (2,2):(17,22,23),(3,2):(146,141,119),(0,2):(36,91,82),(1,2):(133,108,60)}
means={}
for tile in palette:
 x,y=tile;means[tile]=ImageStat.Stat(im.crop((x*w//4,y*h//4,(x+1)*w//4,(y+1)*h//4)).convert('L')).mean[0]
for y in range(h):
 for x in range(w):
  tile=(min(3,x*4//w),min(3,y*4//h))
  if tile not in palette:continue
  red,green,blue,alpha=pixels[x,y];luma=red*.299+green*.587+blue*.114
  detail=max(.55,min(1.45,luma/max(1,means[tile])))
  pixels[x,y]=tuple(max(0,min(255,round(v*detail)))for v in palette[tile])+(alpha,)
parts=[];size=w;assert w==h
while True:
 b=io.BytesIO();im.resize((size,size),Image.Resampling.LANCZOS).save(b,format='DDS',pixel_format='DXT5');parts.append(b.getvalue())
 if size==1:break
 size//=2
header=bytearray(parts[0][:128]);struct.pack_into('<I',header,8,struct.unpack_from('<I',header,8)[0]|0x20000);struct.pack_into('<I',header,28,len(parts));struct.pack_into('<I',header,108,0x401008)
(new/'DW_Atlas_d.dds').write_bytes(bytes(header)+b''.join(p[128:]for p in parts))
check=Image.open(new/'DW_Atlas_d.dds');assert check.size==(w,h) and struct.unpack_from('<I',(new/'DW_Atlas_d.dds').read_bytes(),28)[0]==11
for p,value in protected.items():assert sha(Path(p))==value
report={'status':'PREVIEW_ONLY_NOT_INSTALLED','preserved':protected,'candidate':str(new),'palette':{str(k):v for k,v in palette.items()},'scope':'shared tower and wrench diffuse only; original normal/glow/NIF/gameplay unchanged','reference':'Dwemer Researcher dr_dwarven armor: cool aged metal, pale brass trim, restrained green-blue accent','mipCount':11,'sha256':sha(new/'DW_Atlas_d.dds')}
(e/'RESULT.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print('A original and B bronze byte-preserved; C researcher patina DDS prepared; no installation')
