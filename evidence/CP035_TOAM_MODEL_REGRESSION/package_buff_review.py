from pathlib import Path
import sys,json
sys.path.insert(0,r'G:/SkyrimDev/TTTD/.work/video_deps')
from PIL import Image,ImageDraw,ImageFont
e=Path('G:/SkyrimDev/TTTD/evidence/CP035_MAINTENANCE_REVIEW')
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',19);small=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',14)
labels=[('A','표면 통전','접점 섬광 → 금속 테두리·배관으로 확산'),('B','유도 코일','기계부 발광 + 총열 주변 청백색 코일'),('C','과충전 점화','접점 점화 → 붉은 기계부·짧은 분출 불티')]
frames=[]
for i in range(36):
 sheet=Image.new('RGB',(1440,420),'#11181d');d=ImageDraw.Draw(sheet)
 for j,(key,title,desc) in enumerate(labels):
  im=Image.open(e/key/f'{i:03}.png').convert('RGB').resize((480,338));sheet.paste(im,(j*480,57))
  d.text((j*480+12,5),key+' · '+title,font=font,fill='#f6d897');d.text((j*480+12,32),desc,font=small,fill='#d1d9df')
 d.text((12,398),'승인용 오프라인 시안 / 실제 포탑 모델 사용 / 게임 구현·밝기 검증 아님 / 설치본 미변경',font=small,fill='#a6b7c4');frames.append(sheet)
frames[14].save(e/'A_B_C_COMPARISON.png');frames[0].save(e/'A_B_C_COMPARISON.gif',save_all=True,append_images=frames[1:],duration=85,loop=0)
for key,title,desc in labels:
 tiles=[]
 for i in range(36):
  im=Image.open(e/key/f'{i:03}.png').convert('RGB');tiles.append(im)
 tiles[0].save(e/f'{key}_PREVIEW.gif',save_all=True,append_images=tiles[1:],duration=85,loop=0)
(e/'REVIEW_STATE.json').write_text(json.dumps(dict(status='AWAITING_USER_APPROVAL',concepts=labels,installed=False,gameRuntime=False,scope='maintenance art review only; attack normalization remains highest priority'),ensure_ascii=False,indent=2),encoding='utf-8')
print(str(e/'A_B_C_COMPARISON.gif'))
