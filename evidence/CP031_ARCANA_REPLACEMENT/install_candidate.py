from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile,re,difflib,sys,struct
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD');mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Close Skyrim before deployment'
assert not(e/'RESULT.json').exists(),'Completed transaction is not rerunnable'
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file():assert sha(r/'Source/Native'/p.name)==sha(p),('concurrent source edit',p.name)
assert sha(mod/'TULL Tamriel Tower Defense.esp')==sha(e/'ESP_BEFORE.esp')
sys.path.insert(0,str(r/'.work/disasm_deps'));import pefile
for folder,flag in [('BUILD','ON'),('BUILD_PUBLIC','OFF')]:
 dll=e/folder/'Release/TTTDNative.dll';assert pefile.PE(str(dll)).FILE_HEADER.Machine==0x8664
 assert f'TTTD_DEVELOPER_FEATURES:BOOL={flag}' in (e/folder/'CMakeCache.txt').read_text()
 assert '100% tests passed' in (e/f'{folder}_TEST.log').read_text(encoding='utf-16' if (e/f'{folder}_TEST.log').read_bytes().startswith(b'\xff\xfe') else 'utf-8-sig')
stage=e/'UPDATE_STAGE';shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
dst=stage/'SKSE/Plugins/TTTDNative.dll';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(e/'BUILD/Release/TTTDNative.dll',dst)
shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP031_KO.md')
shutil.copytree(e/'TEXTURE_OPTIONS',stage/'OPTIONS/TextureSets',dirs_exist_ok=True)
for name in ['DW_Atlas_d.dds','DW_Atlas_n.dds','DW_Atlas_g.dds']:
 assert sha(stage/'OPTIONS/TextureSets/01_Original/Data/textures/TTTD'/name)==sha(r/'assets/Data/textures/TTTD'/name)
targets={p.relative_to(stage).as_posix():p for p in stage.rglob('*') if p.is_file()}
pre={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()}
(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps(pre,indent=2))
backup=e/'TRANSACTION_BEFORE';mutations=[];diff=[]
def replace(dst,raw):
 dst=dst.resolve();assert any(str(dst).lower().startswith(str(root.resolve()).lower()+'\\') for root in [mod,r])
 key=('MOD/'+dst.relative_to(mod).as_posix()) if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 if old is not None:
  b=backup/key;b.parent.mkdir(parents=True,exist_ok=True);b.write_bytes(old);assert b.read_bytes()==old
 mutations.append((dst,key,old));dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);assert dst.read_bytes()==raw
try:
 for rel,p in targets.items():replace(mod/rel,p.read_bytes());replace(r/'assets/Data'/rel,p.read_bytes())
 for p in (e/'CANDIDATE/Native').iterdir():
  if not p.is_file():continue
  dst=r/'Source/Native'/p.name
  if dst.exists() and sha(dst)==sha(p):continue
  old=dst.read_text(encoding='utf-8-sig') if dst.exists() else ''
  diff.extend(difflib.unified_diff(old.splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name))
  replace(dst,p.read_bytes())
 meta=mod/'meta.ini';oldmeta=meta.read_text(encoding='utf-8-sig');newmeta=re.sub(r'(?m)^version=.*$', 'version=0.6.4-cp031',oldmeta);replace(meta,newmeta.encode('utf-8'))
 banner='> 최신 후보: **0.6.4-cp031 / 2026-11-27**. 1회 비교용 빔을 실제 연사/장거리/곡사포/화염방사/충전 표시 경로로 교체. TOAM 최종 요청 계약·효과 소유권·월드 좌표 변환 적용, NIF pose 노드 및 핸들 세대 추적 추가. DEV/PUBLIC 빌드·각 CTest3개·좌표27경우·레코드/자산/설치 검증 완료. **게임 미실행: 효과 가시성·피해 정상화·외형 수용은 미확정.** 기존 텍스처 유지, 원본/연구원 청동 옵션 별도 보존. 현재 모드 비활성 상태와 개인 설정 유지. 근거 evidence/CP031_ARCANA_REPLACEMENT/AUDIT_KO.md 및 RESULT.json.\n\n---\n'
 for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:
  p=r/name;replace(p,banner.encode('utf-8')+p.read_bytes())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};allow=set(targets)|{'meta.ini'}
 for rel,value in pre.items():
  if rel not in allow:assert post.get(rel)==value,('non-target edit',rel)
 for rel,p in targets.items():assert post[rel]==sha(p)
 for name in ['DW_Atlas_d.dds','DW_Atlas_n.dds','DW_Atlas_g.dds']:
  rel='textures/TTTD/'+name;assert post[rel]==pre[rel],'Default textures must remain unchanged'
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8')
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 releases=r/'releases';releases.mkdir(exist_ok=True)
 package=releases/'TULL Tamriel Tower Defense - 0.6.4-cp031 DEV Update Candidate.zip'
 with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
  for rel,p in targets.items():z.write(p,rel)
 with zipfile.ZipFile(package) as z:
  assert z.testzip() is None
  for rel,p in targets.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(p)
 public=releases/'TULL Tamriel Tower Defense - 0.6.4-cp031 PUBLIC DLL Candidate.zip'
 with zipfile.ZipFile(public,'w',zipfile.ZIP_DEFLATED) as z:
  z.write(e/'BUILD_PUBLIC/Release/TTTDNative.dll','SKSE/Plugins/TTTDNative.dll');z.write(e/'AUDIT_KO.md','RELEASE_NOTES_CP031_KO.md')
 result=dict(version='0.6.4-cp031',date='2026-11-27',source='IMPLEMENTED',build='DEV/PUBLIC PASS',tests='3/3 each; 27 art parent/world cases',install='DEV existing folder updated; active/disabled profile unchanged',nonTargetInstalled=sum(rel not in allow for rel in pre),DLL=post['SKSE/Plugins/TTTDNative.dll'],package=str(package),packageSHA256=sha(package),publicDLLPackage=str(public),textures='defaults unchanged; both options preserved',runtime='NOT_RUN; visibility and damage normalization NOT CONFIRMED',art='candidate, not user accepted; offline color still only',report=str(e/'AUDIT_KO.md'))
 (e/'RESULT.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(result,indent=2,ensure_ascii=False))
except Exception:
 for dst,key,old in reversed(mutations):
  if old is None:
   if dst.exists():q=e/'FAILED_TRANSACTION_NEW_FILES'/key;q.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(dst),str(q))
  else:dst.write_bytes(old);assert dst.read_bytes()==old
 (e/'ROLLBACK.json').write_text(json.dumps({'restored':len(mutations)},indent=2));raise
