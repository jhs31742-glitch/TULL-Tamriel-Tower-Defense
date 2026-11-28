> 최신 후보: **0.6.1-cp026 / 2026-11-21**. 사용자 승인된 연사탄·화염방사 C·장거리 충전/냉기탄 C·메테오 E·붉은 정비 표면 흐름 B를 게임 코드에 연결하고 기존 DEV에 설치했습니다. 장거리 강화 최대 2000, 바닐라 폭발 NIF 원본 바이트, 비행/충전/분사 광원 포함. DEV/PUBLIC 빌드와 각 CTest3개·57단계 UI·자산/패키지/설치 해시 검증 완료. 개인 설정/비대상 파일/50P 경제/스패너·면역·충돌 훅/SE·AE 정책 보존. **게임 실행 미실시, 기존 VFX 실패는 해결 판정하지 않음.** evidence/CP026_IMPLEMENTATION/{AUDIT_KO.md,RESULT.json}. 밸런스 인계 handoff/CP026_BALANCE_CHAT.

---
> 최신 후보: **0.5.8-cp023 / 2026-11-21**. 승인된 반투명 사거리 전체 ON/OFF, 선택 휠 배경 설정·모드 폴더 저장·기본값 복원, TTTD 포탑 관리 명칭, 마법 VFX 수정/진단 후보를 DEV 설치본에 반영했습니다. DEV/PUBLIC 빌드 및 각각 CTest 2개·브라우저 검사·패키지/비대상 해시 검사 통과. 게임 실행은 미실시이며 VFX 가시성과 실제 MO2 설정 복원은 사용자 QA 대기입니다. SE/AE 허용 정책 유지. 근거: evidence/CP023_WHEEL_SETTINGS/AUDIT_KO.md 및 RESULT.json. 밸런스 논의 프롬프트: handoff/CP023_BALANCE_CHAT/TTTD_밸런스_채팅용_프롬프트.txt. 밸런스 값은 변경하지 않았습니다.

---
이하 이전 단계 기록입니다.

> 최신 후보: **0.5.7-cp021 / 2026-11-21**. 실제 SE 공격 CTD 덤프에서 AddImpact의 포인터 반환 계약 누락을 확인해 수정했다. 피해 처리 전 접촉 필터, HUD 위젯 구분, 최선행 설치 교체, 기본 수령 문구, 50포인트 전체 성장과 v1/v2 원장 환급, 승인된 선택 휠 시안을 포함한다. DEV/PUBLIC 빌드·CTest·브라우저 검사·패키지 대조 및 DEV 설치 반영 완료. 게임은 실행하지 않았으며 CTD 해소·표시·교체·저장 이관은 재시험 필요. 근거: evidence/CP021_ATTACK_CTD_WHEEL/AUDIT_KO.md 및 RESULT.json.
>
> **SE/AE 유지 준칙:** SE 1.5.97과 AE 1.6.1170 허용 정책은 CP020과 byte-identical이다. AE 전체 거부 분기를 추가하지 않는다. Query/Load는 같은 supportsRuntime 함수를 사용하고, 대상 두 버전의 허용 회귀 검사를 유지한다. 실제 덤프는 SE이며 AE 실행 성공을 빌드/허용 검사로 대체하지 않는다.

---
이하 이전 단계 기록이다.
> 최신 후보: 0.5.4-cp018. VFX 전용 경로, 액터 고정, Canvas 미리보기, 근접 배치, 최고 기본 숙련도 코세이브. 일시 정지 원인 미확정. 인게임 QA 대기. evidence/CP018_RUNTIME_POLISH/AUDIT_KO.md

> 최신 후보: 0.5.3-cp017. 철거 참조 수명, 엔진 스패너 피격, 방사 시전자 및 아군 오사 보강. DEV/PUBLIC 빌드·단위 검증 완료, 인게임 QA 대기. 상세: evidence/CP017_WRENCH_CTD/AUDIT_KO.md

# 현재 개발 후보: 0.5.2-cp016 / 2026-11-20

실제 로딩 크래시 덤프와 구 DLL 코드를 대조해 충돌 훅의 잘못된 bool 반환 선언을 확인했습니다. 결과 버퍼 주소/네 인자를 보존하도록 수정하고 로딩·비활성 통과와 독립 MSVC ABI 회귀검사를 추가했습니다. DEV/Public 빌드 및 검사 통과, 게임 검증은 사용자 진행 대기입니다. 상세 증거와 변경 사항은 evidence/CP016_LOAD_CTD/AUDIT_KO.md를 기준으로 합니다. SE1.5.97/AE1.6.1170 정책 유지, 실제 덤프 확인 대상은 SE입니다.

---
이하 이전 단계 기록입니다.

# 현재 개발 후보: 0.5.1-cp015 / 2026-11-20

설치 CTD의 전투 액터 생성/초기화 경로를 수정하고, 예상 착탄 원·적대 NPC 물리쌍 필터·청색 PNG 도면을 연결했습니다. DEV/Public/PEX 빌드 및 검사 통과, 게임 재시험은 사용자 진행 대기입니다. 실제 CTD 해소/물리 접촉은 확인되지 않았습니다. 상세 상태와 테스트 순서는 evidence/CP015_SPAWN_CTD_COLLISION/HANDOFF_KO.md를 기준으로 합니다. SE1.5.97/AE1.6.1170 정책 유지.

---
이하 이전 단계 기록입니다.

# 현재 개발 후보: 0.5.0-cp014 / 2026-11-20

3차 UI/5종 재료/정비 통합/체력 액터/전투 유형을 실제 소스에 연결한 후보입니다. DEV·Public 빌드/각 CTest 통과, 게임 실행은 미실시입니다. 인게임 충돌/피격/도발/ESC는 검증 대기이며 적대 NPC 경계는 이동 보정 방식입니다. 상세 내용과 미구현 범위는 assets/Data/README_TTTD_KO.md 및 evidence/CP014_RUNTIME_INTEGRATION/HANDOFF_KO.md를 참조하십시오. SE1.5.97/AE1.6.1170 정책 유지.

---
이하 이전 단계 기록입니다.

# 현재 개발 후보: 0.4.2 CP009 / 2026-11-20

공격 CTD 경로·재료 조회·스패너 장착 메타데이터·도면형 청사진을 수정한 개발 후보. 빌드/정적 검사 통과, 0.4.2 게임 검증은 미실시. 최신 시험 안내는 NEXT_STAGE.md를 기준으로 한다. SE 1.5.97 및 AE 1.6.1170 정책 유지.

---

이하 이전 단계의 기록이며 현재 상태를 의미하지 않는다.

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



