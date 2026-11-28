from pathlib import Path
import sys,json,hashlib,struct,io,shutil
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD')
sys.path.insert(0,str(r/'.work/cp026_python'))
from PIL import Image,ImageStat
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected={str(p):sha(p)for folder in ['A_Original','B_Bronze_Preserved','C_Researcher_Patina']for p in (e/'VARIANTS'/folder).rglob('*')if p.is_file()}
new=e/'VARIANTS/D_Ingame_Aged_Bronze/Data/textures/TTTD';new.mkdir(parents=True,exist_ok=True)
original=e/'VARIANTS/A_Original/Data/textures/TTTD'
for name in ['DW_Atlas_n.dds','DW_Atlas_g.dds']:shutil.copy2(original/name,new/name)
im=Image.open(original/'DW_Atlas_d.dds').convert('RGBA');pixels=im.load();w,h=im.size
# In-game reference supersedes the cool raw-texture reading used for C.
# Warm dark bronze surfaces and restrained brass edges, rather than silver/patina.
palette={(0,3):(76,57,40),(1,3):(135,107,72),(2,3):(28,28,27),(3,3):(71,45,30),
         (2,2):(17,14,12),(3,2):(148,128,98),(0,2):(27,86,78),(1,2):(132,102,60)}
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
parts=[];size=w
while True:
 b=io.BytesIO();im.resize((size,size),Image.Resampling.LANCZOS).save(b,format='DDS',pixel_format='DXT5');parts.append(b.getvalue())
 if size==1:break
 size//=2
header=bytearray(parts[0][:128]);struct.pack_into('<I',header,8,struct.unpack_from('<I',header,8)[0]|0x20000);struct.pack_into('<I',header,28,len(parts));struct.pack_into('<I',header,108,0x401008)
(new/'DW_Atlas_d.dds').write_bytes(bytes(header)+b''.join(p[128:]for p in parts))
for p,digest in protected.items():assert sha(Path(p))==digest
refs=e/'INGAME_REFERENCES';refs.mkdir(exist_ok=True)
for i,name in enumerate(['codex-clipboard-dd1f7133-8e8c-47c4-b9f9-0889d0a62575.png','codex-clipboard-b7da42aa-cbe2-4aef-982e-a56a57e6436b.png','codex-clipboard-f21169eb-40a3-482b-971e-bf721be15686.png']):
 shutil.copy2(Path('C:/Users/jhs31/AppData/Local/Temp')/name,refs/f'USER_{i+1}.png')
(e/'D_RESULT.json').write_text(json.dumps({'status':'PREVIEW_ONLY_NOT_INSTALLED','reference':'three supplied in-game screenshots','preservedABC':protected,'palette':{str(k):v for k,v in palette.items()},'sha256':sha(new/'DW_Atlas_d.dds'),'scope':'diffuse color only, not a claim of copied armor wear/roughness or identical game lighting'},indent=2),encoding='utf-8')
render=(e/'render_variants.py').read_text().replace("['A_Original','B_Bronze_Preserved','C_Researcher_Patina']","['D_Ingame_Aged_Bronze']")
(e/'render_ingame_variant.py').write_text(render,encoding='utf-8')
print('D warm aged-bronze candidate ready; A/B/C preserved; no installation')
