from pathlib import Path
import json,hashlib,shutil,zipfile
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP049_USER_HOLOGRAM_LAYOUT';d=r/'Source/Tools/HologramEditor';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(m/k)==v for k,v in pre.items());assert json.loads((e/'EDITOR_TEST.json').read_text())['status']=='PASS'
p=d/'README_KR.md';s=p.read_text(encoding='utf-8');p.write_text('''## CP049 사용자 배치·1인칭 화면 조절

현재 설치본 프리셋은 사용자 파일 `TTTD 설치 청사진 홀로그램 (1).json`의 값을 사용한다. 1인칭 XYZ[-28,45,105], Z회전17도, 배율0.76 / 3인칭 XYZ[-19,26,109], Z회전8도, 배율0.61이다. 기본 판44×62에 배율을 곱한다.

1인칭 버튼을 누르면 **1인칭 카메라 미리보기**가 나타난다. 미리보기의 카메라 높이·가로 시야각·시선 각도를 조절할 수 있다. **카메라 기준 좌우/앞뒤/상하** 또는 화면 드래그로 1인칭 판만 움직인다. 저장은 기존 게임의 발 기준 좌표로 변환하므로 DLL 좌표 계약을 바꾸지 않는다. 3인칭 위치·크기는 함께 변경하지 않는다.

카메라 기준값은 높이128/FOV90도/시선0도부터 시작하는 오프라인 참고값이다. 실제 Skyrim 카메라·FOV·캐릭터 키·카메라 모드와 자동 연결되어 있지 않다. 카메라 미리보기 설정 자체는 게임 JSON으로 저장하지 않으며, 게임의 카메라 설정도 바꾸지 않는다. 게임 결과와 맞춰 기준값을 조절한다.

'''+s,encoding='utf-8')
p=d/'README_EN.md';p.write_text('## CP049\n\nThe uploaded user layout is the current preset. A first-person perspective panel supports camera-relative position fields and screen dragging without modifying the third-person layout. Preview camera height, horizontal FOV and pitch are reference settings only; they do not read or modify Skyrim cameras. Export still uses the existing actor-feet coordinate contract.\n\n'+p.read_text(encoding='utf-8'),encoding='utf-8')
layout=(e/'TTTD_Hologram_Layout.json').read_bytes();targets={'SKSE/Plugins/TTTD_Hologram_Layout.json':layout}
for p in d.rglob('*'):
 if p.is_file():targets['Tools/TTTD_HologramEditor/'+p.relative_to(d).as_posix()]=p.read_bytes()
for rel,raw in targets.items():
 for owner,tag in [(m,'MOD'),(r/'assets/Data','PROJECT')]:
  dst=owner/rel
  if dst.exists() and dst.read_bytes()!=raw:
   backup=e/'TRANSACTION_BEFORE'/tag/rel;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,backup)
  dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp049-stage');tmp.write_bytes(raw);tmp.replace(dst)
post={p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()};assert all(post[k]==v for k,v in pre.items() if k not in targets);assert all(post[k]==hashlib.sha256(v).hexdigest() for k,v in targets.items())
assert post['SKSE/Plugins/TTTDNative.dll']==pre['SKSE/Plugins/TTTDNative.dll'] and post['TULL Tamriel Tower Defense.esp']==pre['TULL Tamriel Tower Defense.esp']
archive=r/'releases/TTTD Hologram Editor - CP049.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in d.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(d).as_posix())
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
report=dict(status='PASS',layout=json.loads(layout)['views'],source=str(e/'USER_FORMATION.json'),editor=str(m/'Tools/TTTD_HologramEditor/index.html'),portable=str(archive),installedFiles=len(post),preserved='all installed non-target files including DLL, ESP, INI and attack assets; original formation editor untouched',validation='native parser agrees with JS normalized data; camera math + browser independent-view tests PASS',game='NOT_LAUNCHED; actual camera height/FOV not measured')
(e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'RESULT.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
