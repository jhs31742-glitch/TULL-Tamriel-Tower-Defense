from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/video_deps')
from PIL import Image,ImageDraw,ImageFont
e=Path(__file__).parent;p=e/'PREVIEWS';font=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',n);bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def comparison(files,title,labels,notes,filename):
 im=Image.new('RGB',(1600,670),(17,23,29));d=ImageDraw.Draw(im);d.text((25,12),title,font=bold(30),fill='white');d.text((25,56),'실제 메시 기반 승인용 오프라인 시안 · 게임 적용 전',font=font(20),fill='#b9c6d3')
 for i,(file,label,note) in enumerate(zip(files,labels,notes)):
  im.paste(Image.open(p/(file+'.png')).resize((800,496)),(800*i,94));d.text((800*i+24,596),label,font=bold(26),fill='#f1d38e');d.text((800*i+24,636),note,font=font(19),fill='#d9e3eb')
 im.save(e/filename)
comparison(['W_C','W_D'],'스패너 전체 라인 금빛 글로우',['W-C  전체 라인 · 절제된 발광','W-D  전체 라인 · 강한 발광'],['머리·손잡이의 선과 테두리 전체 / 본체 면 유지','동일한 발광 범위 / 빛의 세기와 번짐 확대'],'WRENCH_LINES_COMPARISON.png')
comparison(['F_D_LIGHT_SMOKE','F_E_MORE_SMOKE'],'화염 재시안 · 불규칙한 화염 덩어리와 전방 확산',['F-G  가벼운 상부 연기','F-H  더 짙은 상부 연기'],['연속 발광선 제거 / 포구만 짧게 백열','불꽃은 동일 / 연기량만 증가'],'FLAME_REFERENCE_COMPARISON.png')
files=sorted(p.glob('F_MOTION_*.png'));assert len(files)==12
frames=[]
for f in files:
 im=Image.new('RGB',(700,490),(17,23,29));im.paste(Image.open(f),(0,56));d=ImageDraw.Draw(im);d.text((16,9),'화염 F-G · 오프라인 동작 시안 · 게임 적용 전',font=bold(21),fill='white');frames.append(im)
frames[0].save(e/'FLAME_REFERENCE_MOTION.gif',save_all=True,append_images=frames[1:],duration=85,loop=0)
model=Image.open(p/'RING_ASSET_2.png');d=ImageDraw.Draw(model);d.rectangle((0,0,800,46),fill=(17,23,29));d.text((15,8),'승인된 유도 링 후보 NIF · 오프라인 형태 확인',font=bold(22),fill='white');model.save(e/'CHARGE_RING_CANDIDATE.png')
# Latest deployment remains intact while rendering approval-only images.
mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');post=json.loads((e/'INSTALLED_POST_HASHES.json').read_text());assert all(hashlib.sha256((mod/k).read_bytes()).hexdigest()==v for k,v in post.items());(e/'POST_REVIEW_INSTALL_CHECK.json').write_text(json.dumps(dict(status='PASS',files=len(post),visualPreviewsNotInstalled=True),indent=2));print('FINAL_REVIEW_COMPOSITION_AND_INSTALL_RECHECK_PASS')
