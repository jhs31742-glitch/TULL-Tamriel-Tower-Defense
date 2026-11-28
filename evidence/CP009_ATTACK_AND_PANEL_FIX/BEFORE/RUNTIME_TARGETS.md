# TTTD 런타임 및 배포 기준

## 0.2.0 HF1 현재 확인 수준
- 0.2.0 SE 1.5.97 DLL 및 Prisma 문서 로드는 실제 로그로 확인했다. 최초 터렛 표시에서 HTFlashGeometry2의 렌더 CTD가 발생했다.
- HF1은 생성형 총구·탄환의 셰이더/텍스처/UV와 몸체 1K 노말맵을 수정한 자산 갱신이다. DLL·PEX·ESP는 동일하다. CTD 해소 및 전투 동작은 게임 재시험 대기다.
- 실제 CPP/Papyrus 빌드 성공, 정적 자산 검사 통과와 게임 동작 확인을 구분한다. AE 실행은 여전히 미검증이다.

- 명칭: TULL 탐리엘 타워 디펜스 / TULL Tamriel Tower Defense
- 플러그인: TULL Tamriel Tower Defense.esp (약어 파일명 사용하지 않음)
- 배포: H:\Modding 2\File Mod Skyrim SE\mods\TULL Tamriel Tower Defense - DEV에 계속 갱신
- 내부 TTTD_ EditorID 및 TTTD*.psc 클래스명은 유지한다. 새 레코드 추가 전에 기존 FormID를 확인한다.
- 호환 준비 기준: SE 1.5.97과 AE 1.6.1170. 다른 AE 버전은 별도 확인 전 보장하지 않는다.
- 현 단계 0.2.0 CP003: FormVersion 44 ESP, SSE PEX, SSE stream-100 NIF 및 DDS와 신규 TTTDNative.dll을 사용한다.
- 확인 수준: SE에서 크기와 30초 소멸 사용자 확인. HF1 모델은 소스/정적/오프라인 렌더 확인, 게임 재확인 대기. AE 게임 검증은 미수행.
- DLL: alandtse CommonLibSSE NG 로컬 SDK 및 기존 SE+AE 정적 라이브러리를 읽기 전용으로 참조했다. 별도 TTTD 빌드 트리에서 빌드했다. Query/Version/Load 진입점을 내보내고 Load에서 SE 1.5.97 / AE 1.6.1170만 허용한다. VR 제외. 엔진 접근은 CommonLib 런타임 접근자·Address Library 경로를 사용한다.
- 네이티브 반복 처리는 외부 33ms 페이서가 최대 1개 주 스레드 태스크만 예약한다. 장면 변경·사격·탐색은 주 스레드에서 처리한다. 로드/새게임에 epoch를 바꾸어 이전 요청을 폐기한다. Prisma 호출은 UI 태스크로 전달한다.
- 로컬에 SE Address Library는 확인됐다. AE 1.6.1170용 라이브러리 및 게임 실행은 미확인이다. 빌드 성공을 두 런타임의 로드 성공으로 간주하지 않는다.
- 잔여시간 UI는 소환 소유자가 가진 수명에서 파생한다. 독립된 별도 30초 타이머로 소멸 시점과 표시를 이중 관리하지 않는다.
