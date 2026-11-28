from pathlib import Path
import sys,json,hashlib
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD')
sys.path.insert(0,str(r/'.work/cp026_python'))
from PIL import Image,ImageDraw,ImageFont
fontpath='C:/Windows/Fonts/malgun.ttf'
font=ImageFont.truetype(fontpath,25);small=ImageFont.truetype(fontpath,20)
sheet=Image.new('RGB',(1920,1000),(26,31,35));draw=ImageDraw.Draw(sheet)
draw.text((24,10),'TTTD 포탑 · 스패너 색감 비교 / 모델별 고정 조명 · 오프라인 렌더 · 게임 미적용',font=font,fill=(225,230,233))
labels=[('A_Original','A · 기존 텍스처'),('B_Bronze_Preserved','B · 새 청동안 보존'),('C_Researcher_Patina','C · 드웨머 연구원 색감 반영')]
for col,(label,title)in enumerate(labels):
 draw.text((col*640+22,58),title,font=font,fill=(210,211,190))
 for row,asset in enumerate(['TOWER','WRENCH']):
  im=Image.open(e/'PREVIEWS'/f'{asset}_{label}.png').convert('RGB')
  sheet.paste(im,(col*640,100+row*440))
draw.text((24,975),'C: 회녹색 금속 본체 + 옅은 황동 테두리 + 차분한 청록 장식 / 형상·노멀·발광맵 유지',font=small,fill=(205,211,213))
sheet.save(e/'TOWER_WRENCH_COMPARISON.png')
report=json.loads((e/'RESULT.json').read_text(encoding='utf-8'))
for p,digest in report['preserved'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest
baseline=json.loads((r/'evidence/CP031_ARCANA_REPLACEMENT/INSTALLED_POST_HASHES.json').read_text())
mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
for rel in ['textures/TTTD/DW_Atlas_d.dds','textures/TTTD/DW_Atlas_n.dds','textures/TTTD/DW_Atlas_g.dds','SKSE/Plugins/TTTDNative.dll','meshes/TTTD/Weapons/TTTD_Wrench.nif']:
 assert hashlib.sha256((mod/rel).read_bytes()).hexdigest()==baseline[rel],rel
report['installedProtected']='3 atlas DDS, DLL and wrench NIF match CP031 installed baseline'
report['preview']=str(e/'TOWER_WRENCH_COMPARISON.png');report['acceptance']='PENDING USER APPROVAL; no install'
(e/'RESULT.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
(e/'REVIEW_KO.txt').write_text('A 기존 원본, B 앞서 만든 새 청동안은 동일 바이트로 보존했습니다.\nC는 연구원 갑옷의 회녹색 금속·옅은 황동 테두리를 참고해 TTTD 공용 atlas의 색을 보정했습니다. 포탑과 스패너 모두 이 atlas를 사용합니다.\n참고 모드 텍스처 픽셀을 복제하지 않았습니다. 형상/노멀/발광맵은 변경하지 않았습니다. 모델별로 동일 조명을 유지한 오프라인 비교이며 Skyrim 조명·반사·발광의 최종 결과가 아닙니다.\n설치본/기본 텍스처/DLL/게임플레이는 변경하지 않았습니다. 승인 후 C를 기본으로 적용하고 A/B를 옵션으로 유지합니다.\n',encoding='utf-8')
print('COMPARISON_READY; original/bronze and installed assets unchanged')
