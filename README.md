# TULL Tamriel Tower Defense (TTTD)

**[Visual development and comic / 개발 레퍼런스와 만화 제작 자료](docs/visual-development/README.md)**

**[1.0 SF18 · Development notes / 개발 연구록과 시행착오](docs/SF18-development-notes.md)**

**[SF18 source, build instructions and FOMOD inputs / 최신 소스와 재빌드 안내](SF18/README.md)**

Native and Papyrus sources are at SF18. Use SF18/Package for the current UI, plugins and assets. Earlier development snapshots below refer to the old CP057 tree, available at [e578a35](https://github.com/jhs31742-glitch/TULL-Tamriel-Tower-Defense/tree/e578a357210b50d761dd45f546ca839a67d1e8ac).

현재 개발 기준은 SF18입니다. 이전 버전의 assets, 복원 스크립트 및 아카이브 명세는 초기 기록용입니다. SF18은 위 재빌드 안내를 이용하세요.

## Historical archive / 이전 기록

문서 갱신: 2026-12-04 / 당시 로컬 준비 후보: **0.6.41-cp130, 게임 재시험 필요**.

- [CP130 개발 경과·시행착오·FOMOD 시안 상태](handoff/DEVELOPMENT_PROGRESS_20261204_KO.md)
- [CP130 항목별 수정·검증](evidence/CP130_INGAME_CORRECTIONS/AUDIT_KO.md) / [재시험 안내](evidence/CP130_INGAME_CORRECTIONS/TEST_GUIDE_KO.md)
- **보관 범위:** 아래 기존 소스/자산은 0.6.23-cp057 스냅샷이다. 이번에는 문서와 선별 검증 근거를 추가했으며 `Source/`·`assets/` 전체를 CP130으로 동기화하지 않았다. CP130 전체 재현 소스나 배포 ZIP이 이번 커밋에 포함됐다는 뜻이 아니다.
- 사용자 후속 플레이에서 유물 모드창고 노출·부팅·재보급·업그레이드가 확인되었다. 리사드 거래·유물 물리·폭발 지속 및 새 CP130 UI/메뉴는 재시험 대상이다.
- FOMOD 필수 안내/사각 체크박스 언어 선택은 **HTML 시안**이며 실제 설치기 반영 전이다. 설치창 크기는 사용자가 조절한다.

## CP057 기존 아카이브 — 당시 기록

- CP057 당시 구현: `Source/`, 당시 게임 자산: `assets/Data/`.
- 구현 실패→수정→검증 흐름: [IMPLEMENTATION_LESSONS_KO.md](IMPLEMENTATION_LESSONS_KO.md).
- CP057 당시 사용자 확인: [CP057 사용자 플레이 보고](evidence/CP057_FLAME_SAFETY/USER_ACCEPTANCE_20261129_KO.md). 화염 F-G 및 기존 공격 이펙트 정상, 해당 플레이 CTD 없음. 장기/모든 환경의 무결함 주장은 아니다.
- 모든 이전 CP 문서·로그·소스 사본·시각 자료의 과거 판정은 보존했다. 별도 Git 커밋 이력이 없던 폴더의 최초 스냅샷이므로 과거 작업일의 커밋을 만들지 않는다.
- 과거 evidence의 NIF/DDS/BLEND/WAV/ESP/PEX/SEQ는 `historical_objects/`에 SHA-256별 1회 보관한다. `ARCHIVE_MANIFEST.json`이 원래 경로와 보관 경로를 매핑한다. 다른 자료는 원래 경로에서 읽을 수 있다.
- 복원: `python restore_archive.py <새로운_빈_폴더>` (Python 표준 라이브러리). 보관 파일 해시를 먼저 검증한다. 기존 게임/모드 폴더에는 직접 복원하지 않는다.
- `.work/` 바로 아래의 자체 진단·수정 스크립트와 기록도 보존했다. 외부 도구 종속성과 덤프는 포함하지 않는다.
- 빌드 캐시, 메모리 덤프, 외부 도구 실행 파일, 중복 배포 ZIP 등은 `EXCLUDED_LOCAL_FILES.json`에 명시했다. 원래 로컬 파일은 삭제하지 않았다. 최신 DEV/PUBLIC 설치 ZIP은 이 비공개 저장소의 릴리스 첨부물로 별도 보관한다.
- 네이티브 빌드는 기존 MSVC/CMake/CommonLibSSE-NG 및 로컬 종속성 경로를 요구한다. 이 저장소만으로 새 PC의 도구 체인 설치가 완료되는 것은 아니다.
- 쿨타임·충전 스택·HUD 밸런싱은 후속 연구이며 이 버전의 구현 기능이 아니다.
