from pathlib import Path
import hashlib,json,zipfile,shutil,subprocess,sys,re
r=Path(r'G:/SkyrimDev/TTTD');data=r/'assets/Data';e=r/'evidence/CP021_ATTACK_CTD_WHEEL';before=e/'INSTALLED_BEFORE';install=Path(r'H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');version='0.5.7-cp021'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(r/'.work/disasm_deps'));import pefile
assert sha(r/'Source/Native/runtime_policy.hpp')==sha(e/'NATIVE_BEFORE/runtime_policy.hpp')
for kind in ['DEV','PUBLIC']:
 assert '100% tests passed' in (e/f'TEST_{kind}.log').read_text(encoding='utf-8-sig')
 assert 'error ' not in (e/f'BUILD_{kind}.log').read_text(encoding='utf-8-sig',errors='replace').lower()
for name in ['native','native-public']:
 dll=r/f'build/{name}/Release/TTTDNative.dll';pe=pefile.PE(str(dll));exports={x.name.decode()for x in pe.DIRECTORY_ENTRY_EXPORT.symbols if x.name};assert {'SKSEPlugin_Query','SKSEPlugin_Load','SKSEPlugin_Version'}<=exports
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
notes='''# TTTD 0.5.7-cp021 DEV Candidate

- 공격 CTD: AddImpact 반환 포인터 계약 수정. 아군/포탑 접촉은 실제 피해 처리 전 접촉 목록에서 제외합니다. 다른 모드의 투사체와 적/환경 충돌 체인은 유지합니다.
- 휠: 상시 HUD 위젯을 일반 메뉴로 오인하던 차단 수정. 콘솔·tm·상호작용 메뉴에서는 차단/종료하며 요청·차단 사유를 로그에 남깁니다.
- 설치: 한도 도달 시 설치 순서가 가장 오래된 포탑 교체. 정비로 수명이 갱신돼도 순서는 유지합니다. 교체 대상의 공간은 신규 배치 검증에서 제외하고, 신규 참조 할당 실패 시 이전 포탑을 보존합니다. 설치 투사체는 액터를 통과해 유효한 지면을 판정합니다.
- 기본 수령 알림을 통합 설치 주문/선택 휠 문구로 정리했습니다.
- 전체 강화 54단계와 설계 해금 3회의 총 비용이 정확히 50포인트입니다. 설계 3회 및 공용 지속시간 4단계는 성장 포인트 소모 없이 기존 재료·숙련·퍽 조건으로 구매합니다. 나머지 효과와 단계 수는 유지합니다.
- 기존 성장 원장은 검증 후 새 비용으로 이관하며 구매 단계/해금은 유지하고 차액을 환급합니다. 성장 코세이브 v3를 저장합니다. 구 버전으로 되돌릴 경우 이전 코세이브도 함께 복원해야 합니다. 세이브 파일을 직접 편집하지는 않습니다.
- 사용자 승인 시안: 중앙 대각선 스패너 머리 확대, S 아래 꼭짓점, A/D 테두리보다 살짝 안쪽. 중앙 쿨다운은 TJDR 방식의 흰색 외곽선 숫자와 정비 칸 전체의 시계방향 반투명 검정 마스크입니다. 10초 미만은 소수 첫째 자리로 표시합니다. 휠이 열려 게임이 멈춘 동안 쿨다운도 멈춥니다.
- SE 1.5.97 / AE 1.6.1170 허용 정책은 변경하지 않았습니다. AE 일괄 차단을 추가하지 않았습니다. DEV/PUBLIC 빌드와 허용 검사는 게임 실행 결과와 구분합니다.

검사: DEV/PUBLIC Release와 CTest, 충돌 훅 반환/접촉 목록/설치 순서/HUD 정책/전체 50포인트/기존 원장 환급, 브라우저 키보드·마우스·편집·마스크·툴팁, 패키지 읽기 및 해시 대조.

인게임 미검증: 공격 CTD 해소, 실제 휠/입력 복원, 아군 통과/적 피해, 한도 초과 설치, 세이브 이관, AE 실행. 게임 QA는 사용자가 진행합니다. 프로필·로드오더·타 모드·세이브는 변경하지 않았습니다.
'''
(data/'RELEASE_NOTES_CP021_KO.md').write_text(notes,encoding='utf-8')
paths=['SKSE/Plugins/TTTDNative.dll','RELEASE_NOTES_CP021_KO.md']+['PrismaUI/views/TTTD/'+n for n in ['panel.html','panel.js','panel-preview.js','panel-i18n.js','wheel.html','wheel.css','wheel.js']]
stage=e/'PACKAGE_STAGE';assert stage.resolve().is_relative_to(e.resolve());shutil.copytree(before,stage,dirs_exist_ok=True)
for rel in paths:dest=stage/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(data/rel,dest)
meta=stage/'meta.ini';meta.write_text(re.sub(r'(?m)^version=.*$','version='+version,meta.read_text(encoding='utf-8-sig')),encoding='utf-8')
allowed=set(paths)|{'meta.ini'};delta=[]
for p in before.rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(before).as_posix();assert (stage/rel).is_file()
 if sha(p)!=sha(stage/rel):assert rel in allowed,rel;delta.append(rel)
deploy='--deploy' in sys.argv
if deploy:
 # Approval records the concrete displayed UI. Refuse replacing the DLL in a running game.
 assert (e/'UI_APPROVAL.json').is_file()
 approval=json.loads((e/'UI_APPROVAL.json').read_text(encoding='utf-8'));assert approval['answer']=='현재 시안 승인'
 for rel,expected in approval['uiHashes'].items():assert sha(data/rel)==expected,rel
 assert subprocess.run(['powershell','-NoProfile','-Command',"if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}else{exit 0}"],capture_output=True).returncode==0,'Skyrim running'
 for p in before.rglob('*'):
  if p.is_file():assert sha(p)==sha(install/p.relative_to(before)),f'Installed baseline drift: {p.relative_to(before)}'
 for rel in paths+['meta.ini']:shutil.copy2(stage/rel,install/rel)
 for p in stage.rglob('*'):
  if p.is_file():assert sha(p)==sha(install/p.relative_to(stage))
payload=install if deploy else stage
manifest=[];release=r/f'releases/TULL Tamriel Tower Defense - {version} DEV Candidate.zip'
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
 for p in sorted(payload.rglob('*')):
  if not p.is_file()or p.name=='meta.ini':continue
  rel=p.relative_to(payload).as_posix();z.write(p,rel);manifest.append({'path':rel,'size':p.stat().st_size,'sha256':sha(p)})
with zipfile.ZipFile(release)as z:
 assert z.testzip()is None
 for row in manifest:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
(e/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
result={'version':version,'buildDev':'PASS','buildPublic':'PASS','nativeTests':'PASS','browserTests':'PASS','fullPurchaseStages':57,'fullPointCost':50,'refundMigration':'PASS_UNIT','SE1597Allowed':'PASS_UNIT','AE1170Allowed':'PASS_UNIT','runtimePolicyByteIdentical':True,'uiApproved':(e/'UI_APPROVAL.json').exists(),'deploy':'PASS' if deploy else 'NOT_DEPLOYED','nonTargetAssetsUnchanged':True,'packageReadback':'PASS','files':len(manifest),'modified':delta,'release':str(release),'sha256':sha(release),'runtimeSE':'NOT_RUN','runtimeAE':'NOT_RUN','gameCTDFix':'PENDING_RETEST'}
(e/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
