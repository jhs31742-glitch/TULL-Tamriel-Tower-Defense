from pathlib import Path
import hashlib,json,shutil,subprocess,re,zipfile,struct
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running; installation deferred, do not operate game'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text())
for k,v in pre.items():
 if k not in {'TULL Tamriel Tower Defense.esp','meta.ini'}:assert sha(mod/k)==v,('unexpected installed drift',k)
for flavor in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig')
 log=(e/f'BUILD_{flavor}.log').read_text(encoding='utf-8-sig');assert 'TTTDNative.dll' in log and not re.search(r'error (?:C\d+|LNK\d+)',log)
assert json.loads((e/'UI_TEST.json').read_text())['status']=='PASS'
# Audit record payloads against the snapshot before the four reviewed ARTO additions.
scope={'__file__':str(e/'verify_esp_scope.py')};exec((r/'evidence/CP037_ART_MODEL_LOADING/verify_esp_scope.py').read_text().split('before=records')[0],scope)
before=scope['records'](e/'ESP_BEFORE.esp');after=scope['records'](mod/'TULL Tamriel Tower Defense.esp')
added=set(after)-set(before);assert {(sig,ident&0xffffff) for sig,ident in added}=={('ARTO',0x850+i) for i in range(4)},added
def fields(body):
 out=[];p=0
 while p<len(body):
  sig=body[p:p+4];n=struct.unpack_from('<H',body,p+4)[0];out.append((sig,body[p+6:p+6+n]));p+=6+n
 assert p==len(body);return out
for key,(flags,body) in before.items():
 assert after[key][0]==flags,key
 if key[0]=='TES4':assert [(s,v) for s,v in fields(body) if s!=b'HEDR']==[(s,v) for s,v in fields(after[key][1]) if s!=b'HEDR']
 else:assert after[key][1]==body,('existing record changed',key)
for i,kind in enumerate(['Rapid','Heavy','LongRange','Howitzer']):
 key=next(k for k in added if (k[1]&0xffffff)==0x850+i)
 f=dict(fields(after[key][1]));assert f[b'MODL'].rstrip(b'\0').decode()==f'TTTD\\CP044\\Hologram_{kind}.nif'
(e/'ESP_SCOPE.json').write_text(json.dumps(dict(status='PASS',addedArtObjects=4,existingRecordsUnchanged=True,mastersAndFlagsUnchanged=True),indent=2))
assets=json.loads((e/'ASSET_VERIFICATION.json').read_text())
for row in assets['models']+assets['textures']:assert sha(e/'CANDIDATE/Data'/row['path'])==row['sha256']
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP041_APPROVED_FIRE_WRENCH_UI/UPDATE_STAGE',stage,dirs_exist_ok=True)
shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
shutil.copy2(mod/'TULL Tamriel Tower Defense.esp',stage/'TULL Tamriel Tower Defense.esp')
shutil.copy2(r/'build/native/Release/TTTDNative.dll',stage/'SKSE/Plugins/TTTDNative.dll')
uiFiles=['panel.html','panel.js','panel-preview.js','panel-i18n.js','wheel.html']
for name in uiFiles:shutil.copy2(r/'assets/Data/PrismaUI/views/TTTD'/name,stage/'PrismaUI/views/TTTD'/name)
audit='''# CP044 / 0.6.12-cp044

ユーザー提供座標: 1人称 [-28,45,105], 3人称 [-4,26,87], 幅44/高さ62/倍率1。

설치 주문을 손에 들고 꺼내면 선택 기종의 청록색 청사진을 표시합니다. 플레이어 발/방향 기준, 1·3인칭 별도 좌표, 수납/장비 변경/메뉴/셀 변경/로드 시 정리. 공격 VFX와 독립된 TOAM ModelReferenceEffect 경로를 사용합니다.

정비 회복은 최대 내구도 기준 기본10%, 강화 최종40/70/100%. 스패너·전체 정비 공통 경로, 최대 내구도 상한 적용. 본문은 현재 총 회복량, 숫자 호버는40/70/100%.

F-G 화염, W-C 금빛 라인, C-B 충전 링, 정비A, D청동, 사거리 정책 및 개인 설정 유지.

DEV/PUBLIC 빌드 및 CTest 각4개, 기존 숫자 호버 브라우저 검사, 메시·텍스처 의존성 및 ESP 추가4개 범위 검사 통과. 게임 실행/조작 없음. 실제 표시·피해·회복은 사용자 검증 전.

좌표 파일: SKSE/Plugins/TTTD_Hologram_Layout.json. 원본 Formation library 또는 정규화 TTTD layout 지원. 파일 수정시각을1초 간격으로 확인하며 잘못된 파일은 이전 정상 배치를 유지합니다.
'''.replace('ユーザー提供座標: 1人称','사용자 좌표: 1인칭').replace('3人称','3인칭').replace('幅44/高さ62/倍率1','가로44/세로62/배율1')
(e/'AUDIT_KO.md').write_text(audit,encoding='utf-8');(stage/'RELEASE_NOTES_CP044_KO.md').write_text(audit,encoding='utf-8')
targets={p.relative_to(e/'CANDIDATE/Data').as_posix() for p in (e/'CANDIDATE/Data').rglob('*') if p.is_file()}|{'TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDNative.dll','RELEASE_NOTES_CP044_KO.md'}|{'PrismaUI/views/TTTD/'+x for x in uiFiles}
assert 'SKSE/Plugins/TTTDSettings.ini' not in targets
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r)
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp044-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel in sorted(targets):replace(mod/rel,(stage/rel).read_bytes());replace(r/'assets/Data'/rel,(stage/rel).read_bytes())
 replace(mod/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.12-cp044',(mod/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 for rel in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:
  p=r/rel;banner='> 최신 DEV **0.6.12-cp044 / 2026-11-27**: 사용자 JSON 좌표의 설치 청사진 홀로그램4종, 정비 기본10%·강화 최종40/70/100%, 현재값 본문·단계별 호버 적용. DEV/PUBLIC 빌드·각 CTest4개·UI·자산·ESP 추가4개·설치 해시 검증. 게임 실행 없음, 실제 표시·회복은 사용자 확인 전. 기존 승인 VFX·개인 설정·프로필 보존. evidence/CP044_INSTALL_HOLOGRAM/RESULT.json 참조.\n\n---\n\n';replace(p,(banner+p.read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()}
 allowed=targets|{'meta.ini'};assert all(post.get(k)==v for k,v in pre.items() if k not in allowed)
 assert set(post)-set(pre)<=allowed
 for rel in targets:assert sha(mod/rel)==sha(stage/rel)==sha(r/'assets/Data'/rel),rel
 packages=[]
 for flavor in ['DEV','PUBLIC']:
  archivePath=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.12-cp044 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(archivePath,'w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(stage.rglob('*')):
    if p.is_file():
     rel=p.relative_to(stage).as_posix();src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;z.write(src,rel)
  with zipfile.ZipFile(archivePath) as z:
   assert z.testzip() is None;assert 'SKSE/Plugins/TTTDSettings.ini' not in z.namelist()
   for rel in z.namelist():
    src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else stage/rel
    assert hashlib.sha256(z.read(rel)).hexdigest()==sha(src)
  packages.append(dict(flavor=flavor,path=str(archivePath),sha256=sha(archivePath)))
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 result=dict(version='0.6.12-cp044',install=str(mod),DLL=sha(mod/'SKSE/Plugins/TTTDNative.dll'),ESP=sha(mod/'TULL Tamriel Tower Defense.esp'),build='DEV/PUBLIC PASS',tests='4/4 each',ui='base10; current40/70/100; existing hover40/70/100 PASS',hologram='4 models,10 textures, user coordinates installed; USER_GAME_TEST_PENDING',repair='10/40/70/100 maxHP; USER_GAME_TEST_PENDING',preserved='approved attack/buff assets, settings, profiles and non-target installed files SHA-identical',game='NOT_LAUNCHED_OR_OPERATED',packages=packages)
 (e/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
except:
 for dst,old in reversed(changes):
  if old is not None:dst.write_bytes(old)
  elif dst.exists():dst.unlink()
 raise
