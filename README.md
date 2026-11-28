# TULL Tamriel Tower Defense — private implementation archive

비공개 개발·시행착오 보관소 / 0.6.23-cp057 / 2026-11-29.

- 현재 구현: `Source/`, 현재 게임 자산: `assets/Data/`.
- 구현 실패→수정→검증 흐름: [IMPLEMENTATION_LESSONS_KO.md](IMPLEMENTATION_LESSONS_KO.md).
- 최근 사용자 확인: [CP057 사용자 플레이 보고](evidence/CP057_FLAME_SAFETY/USER_ACCEPTANCE_20261129_KO.md). 화염 F-G 및 기존 공격 이펙트 정상, 해당 플레이 CTD 없음. 장기/모든 환경의 무결함 주장은 아니다.
- 모든 이전 CP 문서·로그·소스 사본·시각 자료의 과거 판정은 보존했다. 별도 Git 커밋 이력이 없던 폴더의 최초 스냅샷이므로 과거 작업일의 커밋을 만들지 않는다.
- 과거 evidence의 NIF/DDS/BLEND/WAV/ESP/PEX/SEQ는 `historical_objects/`에 SHA-256별 1회 보관한다. `ARCHIVE_MANIFEST.json`이 원래 경로와 보관 경로를 매핑한다. 다른 자료는 원래 경로에서 읽을 수 있다.
- 복원: `python restore_archive.py <새로운_빈_폴더>` (Python 표준 라이브러리). 보관 파일 해시를 먼저 검증한다. 기존 게임/모드 폴더에는 직접 복원하지 않는다.
- `.work/` 바로 아래의 자체 진단·수정 스크립트와 기록도 보존했다. 외부 도구 종속성과 덤프는 포함하지 않는다.
- 빌드 캐시, 메모리 덤프, 외부 도구 실행 파일, 중복 배포 ZIP 등은 `EXCLUDED_LOCAL_FILES.json`에 명시했다. 원래 로컬 파일은 삭제하지 않았다. 최신 DEV/PUBLIC 설치 ZIP은 이 비공개 저장소의 릴리스 첨부물로 별도 보관한다.
- 네이티브 빌드는 기존 MSVC/CMake/CommonLibSSE-NG 및 로컬 종속성 경로를 요구한다. 이 저장소만으로 새 PC의 도구 체인 설치가 완료되는 것은 아니다.
- 쿨타임·충전 스택·HUD 밸런싱은 후속 연구이며 이 버전의 구현 기능이 아니다.
