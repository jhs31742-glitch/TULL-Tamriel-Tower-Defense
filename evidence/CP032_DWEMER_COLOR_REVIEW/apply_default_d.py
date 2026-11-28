from pathlib import Path
import json,hashlib,shutil,subprocess,zipfile,struct
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD');mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0
result=e/'DEFAULT_D_APPLICATION.json';assert not result.exists(),'Already completed; inspect before repeating'
d=e/'VARIANTS/D_Ingame_Aged_Bronze/Data/textures/TTTD/DW_Atlas_d.dds';report=json.loads((e/'D_RESULT.json').read_text())
assert sha(d)==report['sha256'];assert struct.unpack_from('<I',d.read_bytes(),28)[0]==11
default='textures/TTTD/DW_Atlas_d.dds';options='OPTIONS/TextureSets'
aliases={'A_Original':'01_Original','B_Bronze_Preserved':'02_Researcher_Bronze'}
preserved={}
for label,folder in aliases.items():
 for p in (e/'VARIANTS'/label/'Data/textures/TTTD').iterdir():
  for root in [mod,r/'assets/Data']:
   candidate=root/options/folder/'Data/textures/TTTD'/p.name;assert sha(candidate)==sha(p),candidate
   preserved[str(candidate)]=sha(candidate)
pre={p.relative_to(mod).as_posix():sha(p)for p in mod.rglob('*')if p.is_file()}
assert pre[default]==sha(e/'VARIANTS/A_Original/Data/textures/TTTD/DW_Atlas_d.dds'),'Unexpected current default; do not overwrite unreviewed work'
backup=e/'DEFAULT_D_BEFORE';backup.mkdir(exist_ok=True);changed=[]
def write(path,data):
 path=path.resolve();assert path.is_relative_to(r.resolve())or path.is_relative_to(mod.resolve())
 old=path.read_bytes()if path.exists()else None
 if old==data:return
 key=('MOD/'+path.relative_to(mod).as_posix())if path.is_relative_to(mod)else'PROJECT/'+path.relative_to(r).as_posix()
 if old is not None:
  dst=backup/key;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(old);assert dst.read_bytes()==old
 changed.append((path,old));path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);assert path.read_bytes()==data
note=('기본 텍스처: D · 인게임 참고 반영 갈색 청동 / 사용자 승인 2026-11-27\n'
      '포탑 4종과 스패너가 공용 DW_Atlas_d.dds를 사용합니다.\n'
      'A 복원: 01_Original/Data 폴더의 내용을 모드 루트에 덮어쓰기.\n'
      'B 복원: 02_Researcher_Bronze/Data 폴더의 내용을 모드 루트에 덮어쓰기.\n'
      'A/B DDS 원본 바이트 보존. 기본 D 복원용 패키지는 releases의 CP032 D Default Textures.zip.\n'
      '기하·노멀·발광·DLL·ESP·공격 효과·프로필은 변경하지 않음. 게임에서의 최종 색감은 아직 미검증.\n').encode('utf-8')
try:
 for root in [mod,r/'assets/Data']:
  write(root/default,d.read_bytes());write(root/options/'README_KO.txt',note)
 banner='> 외형 기본값 **CP032 D / 2026-11-27 사용자 승인**: 포탑·스패너 공용 diffuse를 D 갈색 청동으로 적용. A 기존/B 청동은 OPTIONS/TextureSets에 원본 보존. DLL·ESP·공격 효과 변경 없음. 실제 게임 색감은 미검증. 근거 evidence/CP032_DWEMER_COLOR_REVIEW/DEFAULT_D_APPLICATION.json.\n\n'
 for name in ['README_KO.md','RUNTIME_TARGETS.md']:write(r/name,banner.encode()+ (r/name).read_bytes())
 contract=r/'ART_PACK_CONTRACT_KO.md'
 write(contract,contract.read_bytes()+('\n\n## CP032 기본 색감 확정 / 2026-11-27\n사용자 승인으로 D 갈색 청동을 기본 diffuse로 적용한다. 포탑 4종과 스패너의 공용 textures/TTTD/DW_Atlas_d.dds만 교체한다. A 기존/ B 새 청동은 OPTIONS/TextureSets/01_Original 및 02_Researcher_Bronze의 Data 구조로 원본 보존한다. 노멀·발광·기하·게임플레이는 동일하다.\n').encode('utf-8'))
 post={p.relative_to(mod).as_posix():sha(p)for p in mod.rglob('*')if p.is_file()};allowed={default,options+'/README_KO.txt'}
 for rel,digest in pre.items():
  if rel not in allowed:assert post[rel]==digest,rel
 for path,digest in preserved.items():assert sha(Path(path))==digest
 assert post[default]==sha(d)==sha(r/'assets/Data'/default)
 package=r/'releases/TULL Tamriel Tower Defense - CP032 D Default Textures.zip'
 with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as z:
  z.write(d,default);z.writestr(options+'/README_KO.txt',note)
  for folder in aliases.values():
   for p in (mod/options/folder).rglob('*'):
    if p.is_file():z.write(p,p.relative_to(mod).as_posix())
 with zipfile.ZipFile(package)as z:
  assert z.testzip()is None;assert hashlib.sha256(z.read(default)).hexdigest()==sha(d)
  for folder in aliases.values():
   for p in (mod/options/folder).rglob('*'):
    if p.is_file():assert hashlib.sha256(z.read(p.relative_to(mod).as_posix())).hexdigest()==sha(p)
 result.write_text(json.dumps({'userAccepted':'D default; A/B preserved','date':'2026-11-27','sourceAndInstalled':'D diffuse SHA match approved candidate','Dsha256':sha(d),'options':aliases,'preservedOptionHashes':preserved,'nonTargetInstalledFiles':sum(x not in allowed for x in pre),'DLL_ESP_Gameplay':'unchanged','runtime':'NOT_RUN','profile':'unchanged; TTTD currently disabled','package':str(package),'packageSHA256':sha(package)},indent=2,ensure_ascii=False),encoding='utf-8')
 print('APPLIED D DEFAULT; A/B exact; non-target installed files unchanged; package reopened and verified')
 print(result);print(package)
except Exception:
 for path,old in reversed(changed):
  if old is not None:path.write_bytes(old);assert path.read_bytes()==old
  elif path.exists():dst=e/'FAILED_NEW_FILES'/path.name;dst.parent.mkdir(exist_ok=True);shutil.move(str(path),str(dst))
 raise
