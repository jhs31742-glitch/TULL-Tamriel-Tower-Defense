from pathlib import Path
import json,hashlib,subprocess,shutil,re,zipfile
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP047_PRIVATE_MORTAR';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');data=e/'CANDIDATE/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(m/k)==v for k,v in pre.items() if k not in {'TULL Tamriel Tower Defense.esp','meta.ini'})
assert json.loads((e/'ESP_SCOPE.json').read_text())['status']=='PASS'
report=json.loads((e/'ASSET_VERIFICATION.json').read_text());assert report['status']=='PASS'
# Independent C++ NIF load catches malformed strings/block sizes; save emitter/transform dump.
exe=r/'evidence/CP046_ART_BINDING_AND_PARTICLES/BUILD/Release/particle_audit.exe'
for row in report['meshes']:
 p=data/row['path'];assert sha(p)==row['sha256'];proc=subprocess.run([str(exe),str(p)],capture_output=True);assert proc.returncode==0,(p,proc.stderr);(e/(p.stem+'_NIF_LOAD.txt')).write_bytes(proc.stdout)
sourceRows=json.loads((e/'SOURCE_INVENTORY.json').read_text())+report['textures']
assert all(sha(Path(row['source']))==row['sha256'] for row in sourceRows)
note='''# CP047 — 곡사포 입자 자체 탑재

2026-11-28 / CP046 위 자산·ESP 수정. DLL과 UI 버전은 0.6.14-cp046 그대로이며 재빌드하지 않았음.

## 적용
- 곡사포 Meteor의 BSValueNode 5/6/35를 전용 번호 1001/1002/1003으로 교체.
- TTTD ESP 자체 ADDN 000854/000855/000856 추가. MasterParticleSystem, cap=0, 기존과 같은 bounds. Sound 없음. 마스터는 Skyrim.esm만 유지.
- 전용 MPS NIF 3개와 DDS 4개를 TTTD/CP047 경로로 탑재. 공용 MPS/EmbersHD/effects 경로를 참조하지 않음.
- 이번 변경은 현재 우선 파일의 모습을 고정하는 작업임. Spark는 원본 게임, Smoke NIF는 CS Particle Patch, Fire NIF는 Embers XD, 연기 DDS는 Better Dragon Breath, 불꽃 DDS는 Embers XD에서 복사. 외부 모드 설치 여부와 이후 교체에 영향받지 않도록 연결까지 분리.
- 원본 파일과 출처 SHA는 evidence/CP047_PRIVATE_MORTAR/SOURCE_INVENTORY.json 및 ASSET_VERIFICATION.json에 기록. 로컬 개발용 후보이며 외부 재배포 허가를 확인한 결과가 아님.
- CP046의 곡사포 방향·추적 수정 보존. 이번에는 세 정수 인덱스와 네 텍스처 문자열만 수정. 입자 컨트롤러·방향·속도·수명·색상 변경 없음.

## 검증
기존 84개 레코드의 헤더·본문 동일. ADDN 3개만 추가. 기존 ESL 플래그와 마스터 동일. 세 인덱스는 조사한 활성 ADDN 200개와 중복 없음. 다른 모드 파일 변경 없음. 설치 시 기존 DLL/UI/설정/홀로그램 좌표/회복량/사거리 보존을 해시로 검증.
종속 그래프: Meteor → 전용 ADDN → 전용 MPS → 전용 DDS. 각 MPS 내부 추가 ADDN/NIF/외부 재질 참조 없음. NIF 4개 독립 파서 로딩 확인.
환경의 무관한 Haze_Arsenal_Marksmanship.esp 및 The Modern Scrolls - Textures.bsa 읽기 실패 때문에 전체 환경에 대한 완전 무결성 판정은 하지 않음.

## 미확인
게임 미실행. 곡사포 후방 꼬리·전용 ADDN 실제 엔진 재생·명중 결과는 사용자 게임 확인 필요. 충전·홀로그램·화염 시각 복구를 이번 작업으로 확인한 것이 아님.
SKSE/Address Library/PrismaUI/Skyrim 본체 등 의도된 기본 실행 의존성은 유지. 다른 모드가 TTTD 전용 경로 또는 동일 새 ADDN 번호를 직접 덮으면 영향 가능. 이번 조치는 공용 ADDN 5/6/35 및 그 공용 자산 교체에 대한 의존을 제거함.
'''
(e/'AUDIT_KO.md').write_text(note,encoding='utf-8');(data/'RELEASE_NOTES_CP047_KO.md').write_text(note,encoding='utf-8')
shutil.copy2(m/'TULL Tamriel Tower Defense.esp',data/'TULL Tamriel Tower Defense.esp')
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(m) or dst.is_relative_to(r)
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 if old is not None:
  owner='MOD' if dst.is_relative_to(m) else 'PROJECT';base=m if owner=='MOD' else r;backup=e/'TRANSACTION_BEFORE'/owner/dst.relative_to(base);backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old)
 changes.append((dst,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp047-stage');tmp.write_bytes(raw);tmp.replace(dst)
try:
 targets={p.relative_to(data).as_posix() for p in data.rglob('*') if p.is_file()}
 for rel in targets:
  replace(m/rel,(data/rel).read_bytes());replace(r/'assets/Data'/rel,(data/rel).read_bytes())
 replace(m/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.14-cp047-assets',(m/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> **CP047 자산 패치 / 2026-11-28:** 곡사포 공용 ADDN 5·6·35 연결을 TTTD 전용 ADDN 1001·1002·1003 및 MPS NIF3/DDS4로 분리하여 DEV 설치 완료. DLL/UI는 CP046 유지. 게임 미실행·실제 재생 미확인. 상세: evidence/CP047_PRIVATE_MORTAR/AUDIT_KO.md 및 RESULT.json.\n\n'
 for name in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:replace(r/name,(banner+(r/name).read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 assert all(sha(Path(row['source']))==row['sha256'] for row in sourceRows)
 post={p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()};allowed=targets|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed)
 assert set(post)-set(pre)<=allowed
 for rel in targets:assert sha(m/rel)==sha(data/rel)==sha(r/'assets/Data'/rel)
 stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP046_ART_BINDING_AND_PARTICLES/UPDATE_STAGE',stage,dirs_exist_ok=True);shutil.copytree(data,stage,dirs_exist_ok=True)
 packages=[]
 for flavor in ['DEV','PUBLIC']:
  dst=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.14-cp047 {flavor} Local Update Candidate.zip'
  with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(stage.rglob('*')):
    if p.is_file():
     rel=p.relative_to(stage).as_posix();src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;z.write(src,rel)
  with zipfile.ZipFile(dst) as z:
   assert z.testzip() is None;assert 'SKSE/Plugins/TTTDSettings.ini' not in z.namelist()
   for rel in z.namelist():
    src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else stage/rel;assert hashlib.sha256(z.read(rel)).hexdigest()==sha(src)
  packages.append(dict(flavor=flavor,path=str(dst),sha256=sha(dst)))
 result=dict(status='PASS',candidate='CP047 asset patch on CP046',install=str(m),installedFiles=len(post),privateADDN={'000854':1001,'000855':1002,'000856':1003},meshes=4,textures=4,DLL='unchanged CP046; no rebuild',preserved='all non-target installed hashes including DLL/UI/INI/layout/PEX; profile text files; all copied external source files',ESP=sha(m/'TULL Tamriel Tower Defense.esp'),game='NOT_LAUNCHED; RUNTIME_UNVERIFIED',packages=packages)
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
except:
 for p,old in reversed(changes):
  if old is not None:p.write_bytes(old)
  elif p.exists():p.unlink()
 # ESP was created through houseCARL before this install transaction; restore original if failed.
 shutil.copy2(e/'ESP_BEFORE.esp',m/'TULL Tamriel Tower Defense.esp')
 raise

