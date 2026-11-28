from pathlib import Path
import json,hashlib,subprocess,shutil,re,zipfile,difflib
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running; do not operate it'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(mod/k)==v for k,v in pre.items()),'Installed file drift'
for flavor in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig')
 assert not re.search(r'error (?:C\d+|LNK\d+)',(e/f'BUILD_{flavor}.log').read_text(encoding='utf-8-sig'))
assert json.loads((e/'UI_TEST.json').read_text())['status']=='PASS'
report=json.loads((e/'ASSET_VERIFICATION.json').read_text());assert report['status']=='PASS'
for row in report['reports']:assert sha(e/'CANDIDATE/Data'/row['path'])==row['sha256']
assert sha(e/'CANDIDATE/Data/meshes/TTTD/CP040/ChargeRing.nif')==sha(r/'assets/Data/meshes/TTTD/CP031/Beam.nif')
allowed_native={'plugin.cpp','CMakeLists.txt','progression_panel.inl','engine_art_vfx.inl','hologram_runtime.inl'}
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.name not in allowed_native:assert p.read_bytes()==(r/'Source/Native'/p.name).read_bytes(),p.name
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP044_INSTALL_HOLOGRAM/UPDATE_STAGE',stage,dirs_exist_ok=True);shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
shutil.copy2(r/'build/native/Release/TTTDNative.dll',stage/'SKSE/Plugins/TTTDNative.dll')
uiFiles=['panel.html','panel.js','panel-preview.js','wheel.html']
for name in uiFiles:shutil.copy2(r/'assets/Data/PrismaUI/views/TTTD'/name,stage/'PrismaUI/views/TTTD'/name)
audit='''# CP045 / 0.6.13-cp045 / 2026-11-28

## 실행 증거와 진단
CP044 사용자 실행 로그: 홀로그램 요청75/효과75/최초 배치0/배치 시간 초과72. 충전 요청130/효과130/최초 배치0/모델 시간 초과34. 화염 최초 배치60, 연사·장거리 탄체 최초 배치133. 최초 배치는 화면 출력·피해 성공을 보증하지 않는다.
원본 영상401.55초. 0~180초12초 간격16개 표본과 첨부7장, 실행 로그를 대조했다. 전체 프레임 검토가 아니다. 후기 구간 연락표도 별도 추출했으나 원인 확정 근거로 사용하지 않는다.
CP044 전후 화염/곡사포 NIF SHA 동일. 최근 홀로그램 추가가 해당 모델 파일을 변경했다는 증거 없음.
홀로그램과 충전은 좌표·발광 전에 3D가 준비되지 않았다. 이전 자체 직렬화 기하의 정확한 엔진 거부 원인은 아직 미확정이다. 기존 오프라인 파서 통과는 엔진 로딩 증명이 아니었다.

## 수정
- 충전 ChargeRing 경로에는 게임에서 출력된 CP031 TOAM Beam과 바이트가 완전히 같은 원본을 설치. 파일 정점 재제작 없이 인스턴스에서 X/Z10배·Y4/512로 축을 압축하여 동심 유도 링 형태로 표시. 진행도0.65~1 균일 확대와 발사 후0.12초 감쇠 유지.
- 충전 인스턴스는 충전 창0.6초마다 폐기하지 않고 숨겨서 유지. 모델 준비와 충전 표시를 분리하고 준비 중에도 수명을 갱신. 회수/월드 리셋/소유자 소멸 시 기존 정리 경로 유지. 준비 상한8초.
- 홀로그램4종은 검증된 원본의 XYZ·경계·정점 형식·정점 수·삼각형·노드 연결 보존. 파일에는 투영 UV와 청사진 shader만 적용하고, 엔진 인스턴스에서 원통을 얇은 직사각형으로 변환. 사용자 좌표/회전/크기 JSON 유지. 원본 파일의 재계산 경계/신규 XYZ를 사용하지 않음. 준비 상한8초, 실패 로그에 실제3D/축/cloneTask 상태를 분리.
- 화염 F-G 자산은 보존. 속도1110×평균 수명0.35=388.5인 원본 입자 이동 길이를512로 간주하던 런타임 사거리 배율을388.5 기준으로 수정. 입자 편차·충돌·지형에 따른 실제 끝점은 게임 확인 필요.
- 곡사포는 native projectile 전환 후 ARTO 전용 숨김 처리가 적용되지 않던 정적 긴 스트립2개(77,84)만 파일 APP_CULLED. 네이티브 입자·컨트롤러·탄도·피해는 변경하지 않음.
- 스패너 W-C, 정비A, 기본회복10/최종40·70·100%, 호버, 사거리·경제·개인 설정 유지.

## 검증과 한계
DEV/PUBLIC 빌드 및 각 CTest4개, 본문/호버 브라우저 검사, 메시 원본 바이트 보존 및 의존성 검사 통과. 설치 후 대상 파일 해시와 비대상 파일/프로필 보존 검사. ESP 변경 없음.
게임 실행/조작/종료 없음. 이번 변경은 수정 후보이며 홀로그램·충전 실제 출력 복구를 판정하지 않는다.
'''
(e/'AUDIT_KO.md').write_text(audit,encoding='utf-8');(stage/'RELEASE_NOTES_CP045_KO.md').write_text(audit,encoding='utf-8')
targets={x['path'] for x in report['reports']}|{'SKSE/Plugins/TTTDNative.dll','RELEASE_NOTES_CP045_KO.md'}|{'PrismaUI/views/TTTD/'+name for name in uiFiles}
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r)
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp045-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel in sorted(targets):replace(mod/rel,(stage/rel).read_bytes());replace(r/'assets/Data'/rel,(stage/rel).read_bytes())
 replace(mod/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.13-cp045',(mod/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 DEV **0.6.13-cp045 / 2026-11-28**: 사용자 CP044 홀로그램·충전 미출력 재현 로그 확인. 충전 TOAM 원본 바이트+인스턴스 링, 홀로그램 원본 기하+인스턴스 평면화, 충전 준비/표시 수명 분리, 화염 이동길이 배율 및 곡사포 정적 스트립 수정. DEV/PUBLIC 빌드·각 CTest4개·UI·자산·설치 검사 통과. **게임 미실행·표시 복구 미판정.** evidence/CP045_VFX_RUNTIME_RECOVERY/RESULT.json 및 AUDIT_KO.md 참조.\n\n---\n\n'
 for rel in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:
  p=r/rel;replace(p,(banner+p.read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};allowed=targets|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed);assert set(post)-set(pre)<=allowed
 for rel in targets:assert sha(mod/rel)==sha(stage/rel)==sha(r/'assets/Data'/rel),rel
 assert post['TULL Tamriel Tower Defense.esp']==pre['TULL Tamriel Tower Defense.esp']
 packages=[]
 for flavor in ['DEV','PUBLIC']:
  archive=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.13-cp045 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(stage.rglob('*')):
    if p.is_file():
     rel=p.relative_to(stage).as_posix();src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;z.write(src,rel)
  with zipfile.ZipFile(archive) as z:
   assert z.testzip() is None;assert 'SKSE/Plugins/TTTDSettings.ini' not in z.namelist()
   for rel in z.namelist():
    src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else stage/rel;assert hashlib.sha256(z.read(rel)).hexdigest()==sha(src)
  packages.append(dict(flavor=flavor,path=str(archive),sha256=sha(archive)))
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 result=dict(version='0.6.13-cp045',install=str(mod),DLL=sha(mod/'SKSE/Plugins/TTTDNative.dll'),ESP=sha(mod/'TULL Tamriel Tower Defense.esp'),build='DEV/PUBLIC PASS',tests='4/4 each',ui='PASS',assetCount=6,chargeResource='SHA-identical to runtime-proven CP031 Beam',hologram='original XYZ/bounds/descriptor/topology preserved; projected UV and private transforms',preserved='ESP, settings, layout, wrench, maintenance, flame asset, balance and non-target installed files SHA-identical',game='NOT_LAUNCHED_OR_OPERATED; VISUAL_RECOVERY_UNVERIFIED',packages=packages)
 (e/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
except:
 for dst,old in reversed(changes):
  if old is not None:dst.write_bytes(old)
  elif dst.exists():dst.unlink()
 raise
