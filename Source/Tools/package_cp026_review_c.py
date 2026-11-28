from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
e=Path('G:/SkyrimDev/TTTD/evidence/CP026_NATIVE_VFX');p=e/'PREVIEWS_C'
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n)
titles={'FLAME':'화염방사 C · 개별 불꽃과 흩어지는 불티','MORTAR':'곡사포 C · 포구 섬광 + 별도 포물선 잔광','FROST':'장거리형 C · 포구 에너지 응축 → 발사'}
results=[]
for name,title in titles.items():
 assert len(list(p.glob(name+'_[0-9][0-9].png')))==48,name
 frames=[]
 for f in range(48):
  raw=Image.open(p/f'{name}_{f:02d}.png').convert('RGB');im=Image.new('RGB',(560,430),'#111b21');im.paste(raw,(0,62));d=ImageDraw.Draw(im)
  d.text((12,7),title,font=font(21),fill='#edcd93')
  d.text((12,37),'실제 자산의 오프라인 연출 시안 · 인게임 동작 미검증',font=font(15),fill='#b8c7ce')
  if name=='FROST':
   crop=raw.crop((128,120,248,240)).resize((144,144));im.paste(crop,(405,264));d.rectangle((404,263,550,409),outline='#536a74');d.text((410,244),'포구 확대',font=font(15),fill='#ccdde2')
   phase='에너지 응축' if f<20 else ('발사 섬광' if f<24 else ('발사' if f<44 else '대기'))
   d.text((15,78),phase,font=font(19),fill='#96e4ff')
  d.text((12,409),'설명용 표적 / 시간·크기·조명은 연출 예시 / 승인 전 미설치',font=font(14),fill='#a2b6bf')
  frames.append(im)
 fn=p/(name+'_C.gif');encoded=[im.quantize(colors=128,dither=Image.Dither.NONE) for im in frames]
 encoded[0].save(fn,save_all=True,append_images=encoded[1:],duration=80,loop=0,disposal=2)
 with Image.open(fn) as check:
  encoded_count=check.n_frames;total_duration=0
  for j in range(encoded_count):check.seek(j);total_duration+=check.info['duration']
  assert encoded_count>=40 and total_duration==3840,(name,encoded_count,total_duration)
 frames[15 if name!='MORTAR' else 27].save(p/(name+'_C_POSTER.png'))
 results.append({'file':str(fn),'source_frames':48,'encoded_frames':encoded_count,'total_duration_ms':total_duration,'sha256':hashlib.sha256(fn.read_bytes()).hexdigest(),'changed_pixels_mean':sum(ImageStat.Stat(ImageChops.difference(frames[5],frames[27])).mean)})
state={'maintenance_surface_buff':'USER_ACCEPTED_2026-11-21','accepted_buff_gif_sha256':hashlib.sha256((e/'PREVIEWS_B/MAINTENANCE_SURFACE_FLOW.gif').read_bytes()).hexdigest(),'maintenance_runtime':'NOT_IMPLEMENTED','attack_visuals':'REVIEW_C_PENDING','superseded_mortar':'Round orb and rigid attached tail rejected by user','superseded_flame':'Dense continuous tongue rejected by user','new_assets':'Three fresh NIF sprite cards and authored DDS; emitter/trajectory motion is offline preview code only','runtime':'NOT_RUN','installed_writes':False,'outputs':results}
(e/'REVIEW_C_STATE.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(state,ensure_ascii=False))
