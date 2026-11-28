from pathlib import Path
import sys
e=Path(__file__).parent
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',25)
small=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',20)
sheet=Image.new('RGB',(1920,1000),(26,31,35));draw=ImageDraw.Draw(sheet)
draw.text((24,10),'TTTD 포탑 · 스패너 A / B / D 비교 — 모델별 고정 조명 · 오프라인 렌더',font=font,fill=(225,230,233))
labels=[('A_Original','A · 기존 텍스처'),('B_Bronze_Preserved','B · 새 청동안'),('D_Ingame_Aged_Bronze','D · 인게임 참고 반영 청동안')]
for col,(label,title)in enumerate(labels):
 draw.text((col*640+22,58),title,font=font,fill=(210,211,190))
 for row,asset in enumerate(['TOWER','WRENCH']):
  sheet.paste(Image.open(e/'PREVIEWS'/f'{asset}_{label}.png').convert('RGB'),(col*640,100+row*440))
draw.text((24,975),'상단: 포탑 / 하단: 스패너 · 기존 시안 원본 그대로 비교 · 설치본 텍스처 변경 없음',font=small,fill=(205,211,213))
dest=e/'ABD_TOWER_WRENCH_COMPARISON.png';sheet.save(dest);print(dest)
