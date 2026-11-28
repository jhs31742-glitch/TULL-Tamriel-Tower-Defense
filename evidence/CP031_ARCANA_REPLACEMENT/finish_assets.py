from pathlib import Path
import sys,shutil,json,hashlib,struct,io
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD');data=e/'CANDIDATE/Data'
sys.path[:0]=[str(r/'.work/cp026_python'),r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly']
from PIL import Image,ImageDraw
from pyn.pynifly import NifFile
mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TOAM_1.0.6_SE_AE_Main')
source=mod/'meshes/TOAM/Arcana/VFX/Arcana_Beam.nif';dest=data/'meshes/TOAM/Arcana/VFX/Arcana_Beam.nif';dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
for shape in NifFile(str(source)).shapes:
 for value in shape.shader.textures.values():
  if not value:continue
  rel=value.replace('\\','/');rel=rel if rel.lower().startswith('textures/') else 'textures/'+rel
  p=data/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(mod/rel,p)
# Standalone color options, never erase the original DDS.
original=e/'TEXTURE_OPTIONS/01_Original/Data/textures/TTTD';modern=e/'TEXTURE_OPTIONS/02_Researcher_Bronze/Data/textures/TTTD'
original.mkdir(parents=True,exist_ok=True);modern.mkdir(parents=True,exist_ok=True)
for name in ['DW_Atlas_d.dds','DW_Atlas_n.dds','DW_Atlas_g.dds']:
 shutil.copy2(r/'assets/Data/textures/TTTD'/name,original/name);shutil.copy2(original/name,modern/name)
im=Image.open(original/'DW_Atlas_d.dds').convert('RGBA');before=im.copy();pixels=im.load()
for y in range(im.height):
 for x in range(im.width):
  red,green,blue,alpha=pixels[x,y]
  if red>blue*1.20 and red>green*1.06 and red>24:
   gray=(red*.25+green*.60+blue*.15)
   pixels[x,y]=(round(red*.42+gray*.32),round(green*.46+gray*.30),round(blue*.60+gray*.25),alpha)
  elif green>red*1.5 and blue>red*1.3 and green>35:
   gray=(green+blue)*.5
   pixels[x,y]=(round(red*.5+gray*.17),round(green*.65),round(blue*.62),alpha)
parts=[];size=im.width
assert im.width==im.height
while True:
 b=io.BytesIO();im.resize((size,size),Image.Resampling.LANCZOS).save(b,format='DDS',pixel_format='DXT5');parts.append(b.getvalue())
 if size==1:break
 size//=2
h=bytearray(parts[0][:128]);struct.pack_into('<I',h,8,struct.unpack_from('<I',h,8)[0]|0x20000);struct.pack_into('<I',h,28,len(parts));struct.pack_into('<I',h,108,0x401008)
(modern/'DW_Atlas_d.dds').write_bytes(bytes(h)+b''.join(b[128:]for b in parts))
sheet=Image.new('RGB',(768,420),(25,25,25));d=ImageDraw.Draw(sheet)
ref=Image.open(e/'COLOR_REFERENCES/textures/armor/dwemerresearcherbyxtudo/dr_dwarven.dds').convert('RGB')
for i,(label,thumb)in enumerate([('RESEARCHER REFERENCE',ref),('TTTD ORIGINAL',before),('TTTD BRONZE OPTION',im)]):
 sheet.paste(thumb.convert('RGB').resize((256,384)),(i*256,30));d.text((i*256+5,9),label,fill='white')
sheet.save(e/'TEXTURE_OPTIONS_COMPARISON.png')
audit=[]
for p in (data/'meshes').rglob('*.nif'):
 n=NifFile(str(p));assert n.root is not None
 audit.append({'path':str(p.relative_to(data)),'nodes':len(n.nodes),'shapes':len(n.shapes),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(e/'FINAL_ASSET_AUDIT.json').write_text(json.dumps(audit,indent=2))
(e/'TEXTURE_OPTIONS/README_KO.txt').write_text('01_Original: 기존 DW Atlas 원본 바이트 보존.\n02_Researcher_Bronze: 연구원 갑옷과 활성 드웨머 리텍을 참고한 저채도 청동 옵션. 원본 그림을 복사하지 않고 TTTD 전용 텍스처만 색 보정.\n각 Data 폴더를 별도 MO2 모드로 설치하고 TTTD 뒤에 배치. 프로필은 자동 변경하지 않음.\n노멀/발광/UV/기하/밸런스 동일. 실제 게임 조명에서 색감은 미검증.\n',encoding='utf-8')
print('Asset parse and original texture preservation OK; color options separate')
