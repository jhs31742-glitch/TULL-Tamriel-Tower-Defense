from pathlib import Path
import json,hashlib,shutil,re,collections
r=Path('G:/SkyrimDev/TTTD');out=Path('G:/SkyrimDev/TTTD_GitHub_Archive');assert not out.exists();out.mkdir()
skip={'.obj','.pch','.pdb','.ipch','.ilk','.lib','.exp','.tlog','.dmp','.pyc','.exe','.zip','.7z','.mp4','.dll','.blend1','.cache','.up2date','.map','.lastbuildstate','.recipe','.vcxproj','.filters','.cmake','.slnx'}
heavy={'.nif','.dds','.blend','.wav','.esp','.pex','.seq'};manifest=[];excluded=[];secret=[]
for p in r.rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(r);parts=rel.parts;reason=None
 if parts[0] in {'.work','build','releases'}:reason='local cache/build output or separately published release ZIP'
 elif any(re.match(r'^build(?:_|$)',x,re.I) or x.lower() in {'__pycache__','node_modules','.git','cmakefiles'} for x in parts[:-1]):reason='generated build/dependency directory'
 elif p.suffix.lower() in skip:reason='dump/tool/build binary/duplicate package/backup'
 if reason:
  excluded.append(dict(path=rel.as_posix(),bytes=p.stat().st_size,reason=reason));continue
 raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
 if p.suffix.lower() in {'.md','.json','.txt','.ini','.py','.js','.inl','.cpp','.h','.hpp','.cmd'} and re.search(rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----)',raw):secret.append(rel.as_posix())
 target=Path('historical_objects')/(h+p.suffix.lower()) if parts[0]=='evidence' and p.suffix.lower() in heavy else rel
 dst=out/target
 if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
 manifest.append(dict(source=rel.as_posix(),stored=target.as_posix(),sha256=h,bytes=len(raw)))
assert not secret,secret
(out/'ARCHIVE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');(out/'EXCLUDED_LOCAL_FILES.json').write_text(json.dumps(excluded,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'README.md').write_text('''# TULL Tamriel Tower Defense — private implementation archive

비공개 개발·시행착오 보관소 / 0.6.23-cp057 / 2026-11-29.

- 현재 구현: `Source/`, 현재 게임 자산: `assets/Data/`.
- 구현 실패→수정→검증 흐름: [IMPLEMENTATION_LESSONS_KO.md](IMPLEMENTATION_LESSONS_KO.md).
- 최근 사용자 확인: [CP057 사용자 플레이 보고](evidence/CP057_FLAME_SAFETY/USER_ACCEPTANCE_20261129_KO.md). 화염 F-G 및 기존 공격 이펙트 정상, 해당 플레이 CTD 없음. 장기/모든 환경의 무결함 주장은 아니다.
- 모든 이전 CP 문서·로그·소스 사본·시각 자료의 과거 판정은 보존했다. 별도 Git 커밋 이력이 없던 폴더의 최초 스냅샷이므로 과거 작업일의 커밋을 만들지 않는다.
- 과거 evidence의 NIF/DDS/BLEND/WAV/ESP/PEX/SEQ는 `historical_objects/`에 SHA-256별 1회 보관한다. `ARCHIVE_MANIFEST.json`이 원래 경로와 보관 경로를 매핑한다. 다른 자료는 원래 경로에서 읽을 수 있다.
- 복원: `python restore_archive.py <새로운_빈_폴더>` (Python 표준 라이브러리). 보관 파일 해시를 먼저 검증한다. 기존 게임/모드 폴더에는 직접 복원하지 않는다.
- 빌드 캐시, 메모리 덤프, 외부 도구 실행 파일, 중복 배포 ZIP 등은 `EXCLUDED_LOCAL_FILES.json`에 명시했다. 원래 로컬 파일은 삭제하지 않았다. 최신 DEV/PUBLIC 설치 ZIP은 이 비공개 저장소의 릴리스 첨부물로 별도 보관한다.
- 네이티브 빌드는 기존 MSVC/CMake/CommonLibSSE-NG 및 로컬 종속성 경로를 요구한다. 이 저장소만으로 새 PC의 도구 체인 설치가 완료되는 것은 아니다.
- 쿨타임·충전 스택·HUD 밸런싱은 후속 연구이며 이 버전의 구현 기능이 아니다.
''',encoding='utf-8')
(out/'restore_archive.py').write_text('''from pathlib import Path
import json,hashlib,sys,shutil
base=Path(__file__).resolve().parent
target=Path(sys.argv[1]).resolve()
assert target!=base and not target.exists(), 'Choose a new empty destination'
rows=json.loads((base/'ARCHIVE_MANIFEST.json').read_text(encoding='utf-8'))
for row in rows:
 source=(base/row['stored']).resolve();dest=(target/row['source']).resolve()
 assert source.is_relative_to(base) and dest.is_relative_to(target)
 assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256'], row['stored']
for row in rows:
 dest=target/row['source'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(base/row['stored'],dest)
print('Restored',len(rows),'files into',target)
''',encoding='utf-8')
(out/'.gitignore').write_text('__pycache__/\n*.pyc\n',encoding='utf-8')
print(json.dumps(dict(includedSourcePaths=len(manifest),storedFiles=sum(1 for p in out.rglob('*') if p.is_file()),excluded=len(excluded),secretPatternsFound=len(secret),storedMB=round(sum(p.stat().st_size for p in out.rglob('*') if p.is_file())/1024**2,1))))
