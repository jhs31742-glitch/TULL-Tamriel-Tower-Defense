from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw,ImageFont
e=Path('G:/SkyrimDev/TTTD/evidence/CP026_NATIVE_VFX');p=e/'PREVIEWS_D'
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n)
focus=json.loads((p/'FRAME_FOCUS.json').read_text(encoding='utf-8'));assert len(focus)==56
frames=[]
for item in focus:
 f=item['frame'];raw=Image.open(p/f'MORTAR_{f:02d}.png').convert('RGB');im=Image.new('RGB',(820,440),'#111b21');im.paste(raw,(0,66));d=ImageDraw.Draw(im)
 d.text((16,9),'곡사포 D · 포구 충전 → 발사 → 화염을 감싸는 세 가닥 궤적',font=font(23),fill='#edcd93')
 d.text((16,42),'뒤쪽 세 끝은 분리 유지 / 오프라인 연출 시안 / 인게임 동작 미검증',font=font(16),fill='#b6c7ce')
 d.text((18,80),item['phase'],font=font(19),fill='#ffd19a')
 x,y=item['focus'];charge=f<22
 box=(x-65,y-65,x+65,y+65) if charge else (x-120,y-70,x+60,y+70)
 crop=raw.crop(tuple(int(v) for v in box)).resize((250,195),Image.Resampling.LANCZOS)
 im.paste(crop,(560,150));d.rectangle((559,149,810,345),outline='#455d68')
 d.text((570,116),'포구 충전 확대' if charge else '화염·궤적 확대',font=font(19),fill='#e5d2a6')
 d.text((570,365),'포구 섬광 포함',font=font(17),fill='#b6c7ce')
 d.text((570,392),'세 가닥 뒤끝 분리',font=font(17),fill='#b6c7ce')
 d.text((16,420),'시간·크기·조명은 검토용 예시입니다. 승인 전 설치하지 않았습니다.',font=font(14),fill='#9fb5c0')
 frames.append(im)
encoded=[im.quantize(colors=128,dither=Image.Dither.NONE) for im in frames]
fn=p/'MORTAR_D.gif';encoded[0].save(fn,save_all=True,append_images=encoded[1:],duration=80,loop=0,disposal=2)
with Image.open(fn) as check:
 count=check.n_frames;duration=0
 for i in range(count):check.seek(i);duration+=check.info['duration']
 assert count>=48 and duration==4480,(count,duration)
frames[32].save(p/'MORTAR_D_POSTER.png')
state={'flame_C':'USER_ACCEPTED','longrange_C':'USER_ACCEPTED','maintenance_B':'USER_ACCEPTED','mortar_D':'REVIEW_PENDING','tail_revision':'Three distinct rear endpoints; no shared tail point. Front strands bow around fire and stay open.','mortar_muzzle':'Warm charge gathering before release flash','runtime':'NOT_RUN','installed_writes':False,'source_frames':56,'encoded_frames':count,'duration_ms':duration,'gif_sha256':hashlib.sha256(fn.read_bytes()).hexdigest(),'approval_scope':'Art direction only; not engine visibility or gameplay pass.'}
(e/'REVIEW_D_STATE.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(state,ensure_ascii=False))
