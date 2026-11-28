from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
e=Path('G:/SkyrimDev/TTTD/evidence/CP026_NATIVE_VFX');p=e/'PREVIEWS_B'
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n)
labels=[('RAPID','A  연사형 · 연속 탄체'),('FLAME','B  방사형 · 화염 지속 분출'),('FROST','C  장거리형 · 냉기탄'),('MORTAR','D  박격포형 · 포물선 탄체')]
for name,_ in labels+[('BUFF','')]:
 assert len(list(p.glob(name+'_[0-9][0-9].png')))==32,name

def encode(frames,name):
 if 'ATTACK' in name:frames=[im.resize((896,680),Image.Resampling.LANCZOS) for im in frames]
 frames=[im.quantize(colors=128,dither=Image.Dither.NONE) for im in frames]
 frames[0].save(p/name,save_all=True,append_images=frames[1:],duration=90,loop=0,disposal=2)
 with Image.open(p/name) as im:assert im.n_frames==32

attack=[];buff=[]
for f in range(32):
 im=Image.new('RGB',(1120,850),'#111b21');d=ImageDraw.Draw(im)
 d.text((22,10),'공격 효과 연결 예시 · 이동 감속 재생',font=font(27),fill='#efcf94')
 d.text((22,49),'실제 NIF의 오프라인 연출 / 크기·속도·발사주기·조명은 인게임 확정값이 아닙니다.',font=font(17),fill='#b9c9ce')
 for i,(name,label) in enumerate(labels):
  x=(i%2)*560;y=82+(i//2)*380
  im.paste(Image.open(p/f'{name}_{f:02d}.png').convert('RGB'),(x,y))
  d.rectangle((x,y,x+560,y+29),fill='#18252b');d.text((x+15,y+4),label,font=font(19),fill='#e2d5b8')
 d.text((22,823),'표적은 설명용 모형입니다. 바닐라 폭발 효과는 이 GIF에 포함하지 않았습니다.',font=font(16),fill='#a6bbc5')
 attack.append(im)
 b=Image.new('RGB',(560,425),'#111b21');b.paste(Image.open(p/f'BUFF_{f:02d}.png').convert('RGB'),(0,65));dr=ImageDraw.Draw(b)
 dr.text((15,7),'정비 버프 B · 포탑 표면을 흐르는 붉은 빛',font=font(22),fill='#efcf94')
 dr.text((15,38),'표면 셰이더 방향 시안 / 게임 연결 전 / 별도 선·띠 제거',font=font(16),fill='#c2cdd0');buff.append(b)
encode(attack,'ATTACK_APPLICATION_EXAMPLES.gif');encode(buff,'MAINTENANCE_SURFACE_FLOW.gif')
attack[8].save(p/'ATTACK_POSTER.png');buff[8].save(p/'BUFF_POSTER.png')
state={'previous_buff_design':'REJECTED_USER','new_buff_design':'SURFACE_FLOW_REVIEW_PENDING','new_buff_implementation':'Blender procedural surface shader only; Skyrim shader/native integration not implemented','attacks':'Actual candidate meshes rendered in illustrative slowed trajectories; not engine footage','frames_each':32,'frame_duration_ms':90,'runtime':'NOT_RUN','installed_writes':False,'changes_between_buff_frames':sum(ImageStat.Stat(ImageChops.difference(buff[0],buff[16])).mean)}
(e/'REVIEW_B_STATE.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(state,ensure_ascii=False))
