from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw,ImageFont
e=Path('G:/SkyrimDev/TTTD/evidence/CP026_NATIVE_VFX');p=e/'PREVIEWS_E'
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n)
focus=json.loads((p/'FRAME_FOCUS.json').read_text(encoding='utf-8'));assert len(focus)==56
frames=[]
for item in focus:
 f=item['frame'];raw=Image.open(p/f'MORTAR_{f:02d}.png').convert('RGB');im=Image.new('RGB',(820,440),'#111b21');im.paste(raw,(0,66));d=ImageDraw.Draw(im)
 d.text((16,9),'곡사포 E · 충전 후 타오르는 메테오 발사',font=font(24),fill='#edcd93')
 d.text((16,42),'불규칙한 핵 + 불꽃·연기·불티 / 오프라인 시안 / 인게임 미검증',font=font(16),fill='#b6c7ce')
 d.text((18,80),item['phase'],font=font(19),fill='#ffd19a')
 x,y=item['focus'];charging=f<22
 box=(x-65,y-65,x+65,y+65) if charging else (x-120,y-70,x+60,y+70)
 crop=raw.crop(tuple(int(v) for v in box)).resize((250,195),Image.Resampling.LANCZOS);im.paste(crop,(560,150));d.rectangle((559,149,810,345),outline='#455d68')
 d.text((570,116),'포구 충전 확대' if charging else '메테오 확대',font=font(19),fill='#e5d2a6')
 d.text((570,365),'타오르는 핵',font=font(17),fill='#b6c7ce');d.text((570,392),'불꽃·연기·불티',font=font(17),fill='#b6c7ce')
 d.text((16,420),'시간·크기·조명은 검토용 예시입니다. 승인 전 설치하지 않았습니다.',font=font(14),fill='#9fb5c0');frames.append(im)
encoded=[im.quantize(colors=128,dither=Image.Dither.NONE) for im in frames]
fn=p/'MORTAR_METEOR_E.gif';encoded[0].save(fn,save_all=True,append_images=encoded[1:],duration=80,loop=0,disposal=2)
with Image.open(fn) as check:
 count=check.n_frames;duration=0
 for i in range(count):check.seek(i);duration+=check.info['duration']
 assert count>=48 and duration==4480,(count,duration)
frames[32].save(p/'METEOR_E_POSTER.png')
state={'mortar_D':'REJECTED_USER','reason':'User wants a flying meteor, not separate wrapping line strands.','mortar_E':'REVIEW_PENDING','presentation':'Irregular molten/crusted core with moving flame, smoke and ember wake; no line/curve objects','muzzle_charge':'Retained','flame_C':'USER_ACCEPTED','longrange_C':'USER_ACCEPTED','maintenance_B':'USER_ACCEPTED','runtime':'NOT_RUN','installed_writes':False,'source_frames':56,'encoded_frames':count,'duration_ms':duration,'gif_sha256':hashlib.sha256(fn.read_bytes()).hexdigest(),'asset_scope':'Fresh meteor core NIF is authored; particle/charge/motion owners are offline preview code only.'}
(e/'REVIEW_E_STATE.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(state,ensure_ascii=False))
