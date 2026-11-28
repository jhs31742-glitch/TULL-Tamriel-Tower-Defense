"""Package offline review images and retain separate user/runtime verdicts."""
from pathlib import Path
import sys
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image, ImageDraw, ImageFont
import hashlib,json,re,sys
root=Path('G:/SkyrimDev/TTTD'); e=root/'evidence/CP026_NATIVE_VFX'; p=e/'PREVIEWS'
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n)
sheet=Image.new('RGB',(1200,1370),'#111b21'); d=ImageDraw.Draw(sheet)
d.text((34,22),'TTTD 공격 · 정비 효과 시안 A',font=font(32),fill='#e6c98b')
d.text((34,72),'실제 제작 NIF의 오프라인 렌더 / 인게임 표시 미검증 / 승인 전 미설치',font=font(19),fill='#b6c4cc')
cards=[('RAPID','A  연사탄','황금색 발광 탄체 + 흰색 중심'),('FLAME','B  화염방사','반투명 불꽃 줄기 + 밝은 총구 중심'),('FROST','C  냉기탄','청록색 결정 탄체 + 흰색 중심'),('MORTAR','D  곡사탄','주황색 발광 구체 + 짧은 꼬리')]
for i,(name,title,caption) in enumerate(cards):
 x=30+(i%2)*590; y=115+(i//2)*355
 d.rounded_rectangle((x,y,x+560,y+338),12,fill='#1c2a31')
 im=Image.open(p/(name+'.png')).convert('RGB').resize((550,265));sheet.paste(im,(x+5,y+5))
 d.text((x+18,y+274),title,font=font(23),fill='#f4dfb4');d.text((x+18,y+306),caption,font=font(17),fill='#becdd3')
d.rounded_rectangle((30,835,1180,1325),12,fill='#1c2a31')
im=Image.open(p/'MAINTENANCE.png').convert('RGB').resize((760,460));sheet.paste(im,(35,845))
d.text((800,890),'E  포탑 관리 버프',font=font(24),fill='#f4dfb4')
for i,line in enumerate(['붉은 분절 띠와 상승 광선','포탑 형상이 보이는 강도','아래에서 위로 흐르는 방향','동작은 별도 GIF로 확인','게임 내 흐름 연결은 승인 후']):d.text((800,948+i*42),line,font=font(18),fill='#becdd3')
d.text((34,1340),'비교 편의를 위해 효과별 확대율을 다르게 적용했습니다.',font=font(16),fill='#8ba2ae')
sheet.save(p/'REVIEW_SHEET.png')
frames=[]
for f in sorted(p.glob('FLOW_*.png')):
 im=Image.open(f).convert('RGB');dr=ImageDraw.Draw(im);dr.rectangle((0,0,480,28),fill='#111b21');dr.text((10,4),'정비 버프 흐름 시안 · 오프라인',font=font(15),fill='white');frames.append(im)
frames[0].save(p/'MAINTENANCE_FLOW.gif',save_all=True,append_images=frames[1:],duration=85,loop=0)
log=(e/'TTTDNative_CP025_USER_QA.log').read_text(encoding='utf-8',errors='replace')
qa={'legendary_and_perk_reset':'PASS_USER_RUNTIME','wrench_hit_improved':'PASS_USER_RUNTIME','economy_and_specs':'USER_OBSERVED','flame_area_taunt':'USER_OBSERVED','magic_vfx':'FAIL_USER_RUNTIME','rapid_bullet_visibility':'FAIL_USER_RUNTIME','wrench_fixed_damage_applied1_count':len(re.findall(r'WRENCH_FIXED_DAMAGE[^\n]*applied=1',log)),'taunt_true_count':len(re.findall(r'TAUNT_RESULT[^\n]*actualTargetMatched=true',log)),'taunt_false_count':len(re.findall(r'TAUNT_RESULT[^\n]*actualTargetMatched=false',log)),'scope':'User reports and captured CP025 log; no new game execution.'}
(e/'USER_QA_CP025.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
installed=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
expected=json.loads((root/'evidence/CP025_ECONOMY/INSTALLED_POST_SHA256.json').read_text(encoding='utf-8-sig'))
changed=[]
for rel,sha in expected.items():
 f=installed/rel
 if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest().lower()!=sha.lower():changed.append(rel)
(e/'INSTALLED_UNCHANGED_CHECK.json').write_text(json.dumps({'checked':len(expected),'changed':changed},indent=2),encoding='utf-8')
print(json.dumps({'qa':qa,'installed_checked':len(expected),'installed_changed':changed,'sheet':str(p/'REVIEW_SHEET.png'),'gif_frames':len(frames)},ensure_ascii=False))
