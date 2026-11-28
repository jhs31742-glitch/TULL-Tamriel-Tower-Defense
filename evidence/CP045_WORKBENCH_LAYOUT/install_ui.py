from pathlib import Path
import hashlib,json,subprocess,zipfile,shutil
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;v=r/'evidence/CP045_VFX_RUNTIME_RECOVERY';mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');stage=v/'UPDATE_STAGE';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0
assert json.loads((e/'UI_TEST.json').read_text())['status']=='PASS'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(mod/k)==value for k,value in pre.items())
audit='''# CP045 작업대 UI 추가 반영

사용자 지시: 오른쪽 강화 목록의 제목·보조 설명 행을 제거하고 왼쪽 스탯처럼 상단 구분선으로 시작한다.

pane-heading 행과 해당 제목 갱신 코드 제거. 강화 목록 상단에 왼쪽 stats와 같은1px/색상의 선을 적용. 포탑별/미해금/공용/정비 화면 모두 동일하며 설정/DEV도 같은 구조를 사용한다. 카드·조건·강화 버튼·숫자 호버는 유지.

브라우저1600×900·1280×720, 각5개 탭 총10화면 검사 통과. 설계/공용/정비 양쪽 상단선 높이 일치, 구분선 색 일치, 제목 DOM 없음, 목록 내용 존재, JS 오류0. 정비10/40/70/100 본문 및40/70/100 숫자 호버 재검사 통과. 게임 미실행.

게임 DLL0.6.13-cp045는 이펙트 수정 후보 그대로 유지한다. UI 캐시는cp045-ui1로 갱신. 이펙트 실제 출력 복구는 사용자 게임 확인 전이다.
'''
(e/'AUDIT_KO.md').write_text(audit,encoding='utf-8');shutil.copy2(v/'RESULT.json',e/'VFX_RESULT_BEFORE_UI.json')
sources={f'PrismaUI/views/TTTD/{name}':r/'assets/Data/PrismaUI/views/TTTD'/name for name in ['panel.html','panel.js','panel.css']};sources['RELEASE_NOTES_CP045_UI_KO.md']=e/'AUDIT_KO.md'
changes=[]
def replace(p,raw):
 old=p.read_bytes() if p.exists() else None
 if old==raw:return
 changes.append((p,old));p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.ui1-stage');tmp.write_bytes(raw);tmp.replace(p)
try:
 for rel,source in sources.items():
  raw=source.read_bytes();replace(mod/rel,raw);replace(stage/rel,raw);replace(r/'assets/Data'/rel,raw)
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()}
 assert all(post[k]==value for k,value in pre.items() if k not in sources);assert set(post)-set(pre)<=set(sources)
 for rel,source in sources.items():assert sha(mod/rel)==sha(stage/rel)==sha(source)
 profile=json.loads((v/'PROFILE_PRE_HASHES.json').read_text());assert all(sha(Path(p))==h for p,h in profile.items())
 result=json.loads((v/'RESULT.json').read_text())
 for pkg in result['packages']:
  archive=Path(pkg['path']);temp=archive.with_suffix('.ui1.zip')
  with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(stage.rglob('*')):
    if p.is_file():
     rel=p.relative_to(stage).as_posix();src=r/'build/native-public/Release/TTTDNative.dll' if pkg['flavor']=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;z.write(src,rel)
  with zipfile.ZipFile(temp) as z:
   assert z.testzip() is None;assert 'SKSE/Plugins/TTTDSettings.ini' not in z.namelist()
   for rel in z.namelist():
    src=r/'build/native-public/Release/TTTDNative.dll' if pkg['flavor']=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else stage/rel;assert hashlib.sha256(z.read(rel)).hexdigest()==sha(src)
  temp.replace(archive);pkg['sha256']=sha(archive)
 result['ui']='removed right heading; matched left divider; ten views + maintenance hover PASS';result['uiCache']='0.6.13-cp045-ui1'
 (v/'RESULT.json').write_text(json.dumps(result,indent=2));(v/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 report=dict(status='PASS',version='0.6.13-cp045',uiCache='cp045-ui1',changed=[k for k in pre if pre[k]!=post[k]],added=sorted(set(post)-set(pre)),DLLandESP='SHA-identical to CP045 VFX candidate',game='NOT_LAUNCHED')
 (e/'RESULT.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
except:
 for p,old in reversed(changes):
  if old is not None:p.write_bytes(old)
  elif p.exists():p.unlink()
 raise
