# TTTD 런타임 및 배포 기준

- 명칭: TULL 탐리엘 타워 디펜스 / TULL Tamriel Tower Defense
- 플러그인: TULL Tamriel Tower Defense.esp (약어 파일명 사용하지 않음)
- 배포: H:\Modding 2\File Mod Skyrim SE\mods\TULL Tamriel Tower Defense - DEV에 계속 갱신
- 내부 TTTD_ EditorID 및 TTTD*.psc 클래스명은 유지한다. 새 레코드 추가 전에 기존 FormID를 확인한다.
- 호환 준비 기준: SE 1.5.97과 AE 1.6.1170. 다른 AE 버전은 별도 확인 전 보장하지 않는다.
- 현 단계: FormVersion 44 ESP, SSE PEX, SSE stream-100 NIF 및 DDS를 사용. 신규 네이티브 DLL은 없다.
- 확인 수준: SE에서 크기와 30초 소멸 사용자 확인. HF1 모델은 소스/정적/오프라인 렌더 확인, 게임 재확인 대기. AE 게임 검증은 미수행.
- 향후 DLL: 실제 CommonLibSSE-NG·SKSE 선언 확인, SE/AE 로더 진입점, 런타임별 API/Address Library 구분, 주 스레드 작업, 로드/새게임/사망 정리를 검증한다. SE 오프셋을 AE에 그대로 적용하지 않는다.
- 잔여시간 UI는 소환 소유자가 가진 수명에서 파생한다. 독립된 별도 30초 타이머로 소멸 시점과 표시를 이중 관리하지 않는다.