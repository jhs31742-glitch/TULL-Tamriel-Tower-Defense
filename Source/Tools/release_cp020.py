from pathlib import Path
import hashlib,json,zipfile,shutil,subprocess,sys
r=Path(r'G:/SkyrimDev/TTTD');data=r/'assets/Data';install=Path(r'H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');e=r/'evidence/CP020_SELECTION_WHEEL';before=r/'evidence/CP019_EFFECTS_RAPID_WRENCH/INSTALLED_BEFORE'
version='0.5.6-cp020';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert before.is_dir()
# Refuse deployment while Skyrim is running. The user owns game QA.
process=subprocess.run(['powershell','-NoProfile','-Command',"if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}else{exit 0}"],capture_output=True);assert process.returncode==0,'Skyrim running'
sys.path.insert(0,str(r/'.work/disasm_deps'));import pefile
for name in ['native','native-public']:
 dll=r/f'build/{name}/Release/TTTDNative.dll';pe=pefile.PE(str(dll));exports={x.name.decode()for x in pe.DIRECTORY_ENTRY_EXPORT.symbols if x.name};assert {'SKSEPlugin_Query','SKSEPlugin_Load','SKSEPlugin_Version'}<=exports
 assert 'error ' not in (e/('BUILD_DEV.log' if name=='native' else 'BUILD_PUBLIC.log')).read_text(encoding='utf-8-sig',errors='replace').lower()
# Preserve the ESP before any further packaging operation (already edited through houseCARL).
shutil.copy2(install/'TULL Tamriel Tower Defense.esp',data/'TULL Tamriel Tower Defense.esp')
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
note='''# TTTD 0.5.6-cp020 DEV Candidate

## 포탑 선택
- 손에 장착하는 설치 주문을 `TTTD 포탑 설치` 하나로 통합했습니다. 기존 다른 3종 주문은 진행 동기화 시 제거하며 설계 해금·투자 기록은 유지합니다.
- 포탑 정비 능력 사용 → 일시정지 선택 휠. W 연사형 / S 방사형 / A 장거리형 / D 박격포형 / 중앙 Z 전체 정비. 마우스 클릭 지원, ESC 취소.
- 중앙 스패너와 큰 포탑 아이콘을 사용합니다. 타입 이름은 휠에서 숨기고 미해금 설계 선택은 차단합니다.
- 전체 정비 쿨다운은 중앙에 남은 초로 표시합니다. 쿨다운 중에도 포탑 종류는 선택할 수 있습니다. 일시정지 중 쿨다운은 감소하지 않습니다.
- 같은 세션에서 선택을 유지하며 게임 불러오기/새 게임 시 연사형으로 초기화합니다. 비행 중인 설치 투사체는 시전 시점 종류를 유지합니다.
- 착탄 미리보기 원 안에 선택 W/S/A/D를 표시합니다. 기존 투명 Canvas 전체 지우기 방식은 유지했습니다.
- 콘솔·다른 메뉴·tm 상태에서는 휠을 종료합니다. PrismaUI Focus/Unfocus의 일시정지·입력 캡처·메뉴 컨텍스트를 사용합니다.
- 작업대 설정 → 포탑 선택 휠 → 위치·크기 편집. 드래그 이동, 휠/슬라이더 크기 조절, 저장·취소·초기화. 표시 ON/OFF는 없습니다.

## 이전 QA 수정 후보 포함
- 연사형 ArrowProjectile의 별도 AddImpact 가상 함수에도 아군/포탑 충돌 차단을 연결했습니다. 미사일 경로만 처리하던 누락을 수정했습니다.
- 연사형 투사체에 실제 프로필 사거리와 속도를 명시했습니다. 대상 탐색에서도 모든 포탑 프록시를 제외합니다.
- 마법 투사체 베이스를 명시하고 투명도·첫 발 모델 진단 로그를 추가했습니다. NIF/ESP 경로를 역슬래시로 정규화하고 독립 발광 코어/화염 리본을 추가했습니다. 기존 바닐라 기반 입자·소리 연결은 유지합니다. 화면에서 이펙트가 사라진 직접 원인은 아직 확정되지 않았습니다.
- 스패너 조정 나사 끝을 닫고 면 방향을 정리했습니다. 턱 철판 두께를 조정해 겹친 표면을 분리했습니다. 불투명 재질·기존 외형·WeaponMace 노드는 유지합니다.
- 전설화 정책 유지: 조건·피해 모두 최고 도달 기본 제련/마법부여 숙련도 사용. 구매한 투자 유지, 신규 투자 퍽은 현재 보유 기준. 이전 미기록 최고치는 복원할 수 없습니다.

## 검증 상태와 재시험
- DEV/PUBLIC Release 빌드, 네이티브 CTest, 실제 HTML 브라우저 입력/클릭/드래그/저장/취소/쿨다운/해상도 검사, NIF 참조 검사와 배포 ZIP 해시 대조를 수행합니다.
- 게임은 실행하지 않았습니다. SE 1.5.97 및 AE 1.6.1170 런타임 결과, 마법 VFX/연사형 자해·사거리/스패너 시각 개선은 인게임 확인 필요입니다.
- 확인: 휠에서 다른 조작 차단·ESC/콘솔/tm 종료 후 조작 복원, 양손 연속 설치와 종류 유지/로드 초기화, 중앙 전체 정비 쿨다운과 HUD 편집 저장.
- 활성 프로필·로드오더·다른 모드·세이브는 수정하지 않습니다. CP018 설치본은 evidence/CP019_EFFECTS_RAPID_WRENCH/INSTALLED_BEFORE에 보존되어 있습니다.
'''
(data/'RELEASE_NOTES_CP020_KO.md').write_text(note,encoding='utf-8');(e/'AUDIT_KO.md').write_text(note,encoding='utf-8')
relpaths=['TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDNative.dll','meshes/TTTD/Weapons/TTTD_Wrench.nif','RELEASE_NOTES_CP020_KO.md']
relpaths += ['meshes/TTTD/VFX/'+n for n in ['FlameSpray.nif','IceLance.nif','FrostCharge.nif','MortarOrb.nif']]
relpaths += ['PrismaUI/views/TTTD/'+n for n in ['panel.html','panel.js','panel-preview.js','index.html','wheel.html','wheel.js','wheel.css']]
for rel in relpaths:dest=install/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(data/rel,dest);assert sha(data/rel)==sha(dest)
meta=install/'meta.ini';s=meta.read_text(encoding='utf-8-sig');s=s.replace('version=0.5.4-cp018','version='+version);meta.write_text(s,encoding='utf-8')
allowed=set(relpaths)|{'meta.ini'};delta=[]
for p in before.rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(before).as_posix();after=install/rel;assert after.is_file(),f'Removed {rel}'
 if sha(p)!=sha(after):assert rel in allowed,f'Unexpected modification {rel}';delta.append(rel)
for p in install.rglob('*'):
 if p.is_file() and not (before/p.relative_to(install)).exists():assert p.relative_to(install).as_posix() in allowed,f'Unexpected addition {p}'
manifest=[];release=r/f'releases/TULL Tamriel Tower Defense - {version} DEV Candidate.zip'
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for p in sorted(install.rglob('*')):
  if not p.is_file() or p.name=='meta.ini':continue
  rel=p.relative_to(install).as_posix();z.write(p,rel);manifest.append({'path':rel,'size':p.stat().st_size,'sha256':sha(p)})
with zipfile.ZipFile(release)as z:
 assert z.testzip() is None
 for row in manifest:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
(e/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
result={'version':version,'buildDev':'PASS','buildPublic':'PASS','exports':'PASS','deploy':'PASS','packageReadback':'PASS','release':str(release),'sha256':sha(release),'files':len(manifest),'modified':delta,'protectedBeforeFilesUnchangedExceptAllowlist':True,'runtime':'NOT_RUN','legendaryRuntime':'NOT_RUN','artAcceptance':'PENDING_USER_GAME_QA'}
(e/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
