from pathlib import Path
import sys
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/video_deps')
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).parent;f=p/'PREVIEWS';font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n);bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def board(name,title,labels,notes):
 im=Image.new('RGB',(1600,700),(17,23,29));d=ImageDraw.Draw(im);d.text((30,14),title,font=bold(30),fill='white');d.text((30,57),'승인용 시안 · 실제 메시 기반 오프라인 렌더 · 게임 적용 전',font=font(20),fill='#aebbc8')
 for i,(fn,label,note) in enumerate(zip(name,labels,notes)):
  x=i*800;im.paste(Image.open(f/(fn+'.png')),(x,98));d.text((x+25,618),label,font=bold(25),fill='#f0cd8a');d.text((x+25,657),note,font=font(20),fill='#d9e3eb')
 return im
board(['C_A_2','C_B_2'],'충전 형태 비교',['C-A  포구 응축형  [권장]','C-B  유도 링형'],['안쪽으로 모이는 입자 + 작은 중심핵','포구 축에 정렬된 얇은 링 + 중심핵']).save(p/'CHARGE_COMPARISON.png')
board(['F_A','F_B'],'화염 분사 형태 비교',['F-A  집중 확산형','F-B  넓은 난류형  [권장]'],['좁은 백열 시작부 → 점차 넓어지는 화염','더 풍성하게 벌어지는 불꽃 덩어리와 입자']).save(p/'FLAME_COMPARISON.png')
board(['W_A','W_B'],'스패너 기본 글로우 비교',['W-A  청록 문양 발광  [권장]','W-B  금빛 문양 발광'],['보석·헤드 문양 상시 발광 / 금속 유지','정비 A안과 색을 맞춘 따뜻한 상시 발광']).save(p/'WRENCH_COMPARISON.png')
frames=[]
for j,t in enumerate(['0.10초','0.33초','0.60초']):
 im=Image.new('RGB',(1200,440),(17,23,29));d=ImageDraw.Draw(im)
 for i,mode in enumerate(['A','B']):
  im.paste(Image.open(f/f'C_{mode}_{j}.png').resize((600,390)),(600*i,45));d.text((600*i+20,8),f'C-{mode}  충전 {t}',font=bold(23),fill='white')
 frames.append(im)
frames[0].save(p/'CHARGE_PHASES.gif',save_all=True,append_images=frames[1:],duration=[180,180,900],loop=0)
print('COMPOSED_REVIEW_BOARDS')
