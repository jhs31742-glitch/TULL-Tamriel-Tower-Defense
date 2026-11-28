from pathlib import Path
import sys,json,hashlib
e=Path(__file__).parent;sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',20)
sheet=Image.new('RGB',(1920,1000),(26,31,35));draw=ImageDraw.Draw(sheet)
draw.text((24,10),'TTTD 인게임 참고 반영 / 모델별 고정 조명 · 오프라인 색감 시안 · 미적용',font=font,fill=(225,230,233))
labels=[('B_Bronze_Preserved','B · 보존한 새 청동안'),('C_Researcher_Patina','C · 직전 회녹색 해석'),('D_Ingame_Aged_Bronze','D · 인게임 참고의 갈색 청동')]
for col,(label,title)in enumerate(labels):
 draw.text((col*640+22,58),title,font=font,fill=(210,211,190))
 for row,asset in enumerate(['TOWER','WRENCH']):sheet.paste(Image.open(e/'PREVIEWS'/f'{asset}_{label}.png').convert('RGB'),(col*640,100+row*440))
draw.text((24,975),'D: 어두운 갈색 청동 + 차분한 황동 장식 / 색 보정 후보 · 복장 마모 질감을 복제한 결과는 아님',font=small,fill=(205,211,213))
sheet.save(e/'INGAME_COLOR_CORRECTION_COMPARISON.png')
report=json.loads((e/'D_RESULT.json').read_text())
for p,digest in report['preservedABC'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest
old=json.loads((e.parent/'CP031_ARCANA_REPLACEMENT/INSTALLED_POST_HASHES.json').read_text())
mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
for rel in ['textures/TTTD/DW_Atlas_d.dds','textures/TTTD/DW_Atlas_n.dds','textures/TTTD/DW_Atlas_g.dds','SKSE/Plugins/TTTDNative.dll']:
 assert hashlib.sha256((mod/rel).read_bytes()).hexdigest()==old[rel]
report['installed']='unchanged: atlas and DLL match CP031 baseline';report['preview']=str(e/'INGAME_COLOR_CORRECTION_COMPARISON.png')
(e/'D_RESULT.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print('D comparison ready; A/B/C and installed files unchanged')
