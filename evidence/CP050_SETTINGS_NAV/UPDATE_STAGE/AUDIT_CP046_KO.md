# TTTD 구현·코드·외부 의존성 자체감사

대상: 0.6.14-cp046 후보 / 2026-11-28 / 현재 TuLED (SL) 환경.

## 개요와 판정 경계

현행 네이티브 빌드 포함 파일39개의 관계, 네이티브 실행·훅·수명·저장·UI 경로, Papyrus 6개, ESP 연결, 실행 모델·재질·외부 ADDN 및 실제 MO2 공급자를 검토했다. 이전 성공 CP038과 CP040~045 실패를 비교했다. 미사용 구형 VFX 소스는 현행 코드와 구분했다.

정적 감사와 호스트 테스트는 실제 픽셀·피해·충돌·엔진 ABI 전체를 증명하지 않는다. 게임은 실행·조작·종료하지 않았다. 특히 새 홀로그램의 실제 표시는 아직 성공 판정 전이다. 오류가 더 없다고 보증하는 감사가 아니다.

## 확인된 문제 및 조치

|ID|구분|확인 내용|CP046 조치|
|---|---|---|---|
|V1|실행 실패/원인 일부 미확정|충전은 CP038 Beam 경로에서 출력됐고 CP040 신규 경로 변경 후 실패. CP045는 파일 바이트만 원복했으며 최초 배치0|충전3개·홀로그램4개 ARTO를 실제 성공한 CP031/Beam 경로로 연결. 신규 모델 기하 대신 전용 인스턴스 변환 사용|
|V2|재질 구현 결함|화염의 유일한 자체 주 입자98을 연무로 오인해 CP041 회색 gradient로 변경|CP038 뜨거운 gradient 복원|
|V3|조건부 자산 충돌|화염 ADDN5/34의 외부 MPS는 현재 Embers XD 공급. 자체 분사와 겹치며 합성 방향·입자 특성이 외부 모델에 종속|해당 외부 ADDN 다섯 가지를 주 모델에서 분리. 자체 emitter·제어기·원뿔만 유지|
|V4|합성 방향 결함|곡사포 AddOnNode35 -90X와 현재 MPS의 -90X가 중복돼 방출축이 -Z|자체 부착 노드만 Z180/Y=-27.567로 교정. 현재 실제 MPS와 합성한 방출축 -Y 검증. 추가로 표시 노드 +Y를 현재 속도 방향에 맞춰 상승/하강에서도 뒤쪽 유지; 물리·피해는 수정하지 않음|
|A1|공유 경로 점유|중립 DDS를 TTTD에도 포함했지만 textures/TOAM 경로를 점유. 현재 TOAM 복사본과 SHA 동일하며 TOAM 자체가 필수인 것은 아님|자체 TTTD 경로로 복사·연결. SHA가 같은 기존 공용 경로 복사본만 백업 후 TTTD에서 제거. TOAM 모드 파일은 수정하지 않음|
|A2|추가 전역 텍스처 영향|곡사포 직접 재질5경로의 현재 공급자에 Particle Patch·Glorious Gradients·기본 특수효과팩 포함|이미 포함된 전용 TTTD/VFX 바닐라 복사본으로 직접 재질 연결을 분리|
|C1|정리 경로 결함|기존 Detach는 슬롯만 초기화해 공통 VFX·proxy 정리를 우회|retire 경로를 사용하도록 통일|
|C2|소유권 검사 결함|AcceptCombatProxy에 잘못된 Actor가 전달되면 외부 Actor도 quarantine 대상이 될 수 있었음. 사용자 실행에서 발생했다는 증거는 없음|자체 proxy base가 아닌 Actor는 수정·삭제 없이 거부|
|C3|실패 격리 보강|ARTO 모델 불일치를 로그로만 남기고 form 포인터를 유지|불일치 form은 비활성화해 잘못된 모델 요청 차단|
|C4|신규 홀로그램 복제 보강|복제 결과 캐스팅 전 RTTI, 커밋 후 연결 검사 및 임시 거부 재시도 보강 필요|타입 검사, 연결 검증/원복, 1초 간격 재시도. 공유 원본·GPU 버퍼는 수정하지 않음|
|C5|UI 스레드 경계 보강|wheelContext가 main에서 UI view/focus를 조회하고 editor 상태가 두 스레드에 공유됨|focus 조회는250ms 간격 UI 작업으로 이동하고 main 종료 요청은 epoch 검사 후 전달. editor 상태 atomic화|
|P1|배포 소스 불일치|실행 PEX/네이티브 등록은8개지만 assets의 Native.psc에는4개만 있었음|Source/Scripts의 현행6개를 배포 소스에 동기화. 실행 PEX는 변경하지 않음|
|U1|UI 캐시 결함|기본 panel.css는 변경됐으나 URL이v0.4.2로 남음|cp046 캐시 키로 갱신. 오른쪽 제목 행 제거·구분선 정렬 유지|
|D1|요구사항 문서 시차|과거 문구는 PrismaUI 부재 시 표시만 생략한다고 했으나 현행 해금·작업대·휠은 UI가 필요|현행 필수/선택 의존성을 문서 상단에서 구분|

V1의 정확한 엔진 내부 거부 이유는 확정하지 않았다. 동일 모델 바이트가 서로 다른 경로에서 다른 결과를 보였다는 관찰과 성공 경로 복원을 구분한다. 타임아웃 연장이나 파서 통과만으로 해결 판정하지 않는다.

## 현행 의존성

|의존성|성격|검사·제한|
|---|---|---|
|Skyrim.esm|ESP 유일 마스터|TTTD dangling/missing master0. 글로벌 바닐라 자료는 다른 모드가 덮을 수 있음|
|SKSE·대상 Address Library|필수|SE1.5.97/AE1.6.1170만 허용. 실제 AE 실행은 미검증|
|Microsoft VC++ 런타임|필수|후보 DLL import에서 MSVCP/VCRUNTIME/UCRT 확인|
|PrismaUI V1 API|작업대·해금·선택휠에 필요|RequestPluginAPI 실패 시 null 처리. 현행 진행 흐름에서 단순 장식용 선택 사항은 아님|
|TTTDNative 및 바닐라 Papyrus|필수|PEX에 네이티브8개가 존재하며 현행 C++8개와 대응. PapyrusUtil/JContainers/po3/SPID 의존 호출은 현행 자체 스크립트에서 발견되지 않음|
|TOAM ESP/DLL|불필요|직접 DLL import·ESP master가 아님. 필요한 중립 DDS는 원래도 포함돼 있었고 이번에는 자체 경로로 분리|
|Experience|선택|해당 API에 직접 의존하지 않음. 엔진 처치/기여 처리를 사용하며 실제 XP 귀속은 별도 게임 확인 필요|
|MPS ADDN5·6·35|남는 바닐라·환경 의존성|곡사포의 spark/smoke/fire 부가 효과. 현재35의 공급자는 Embers XD. 현재 파일 SHA와 합성 방향은 POSE_CONTRACT.json에 기록|
|바닐라 sound/actor/physics/camera|의도된 엔진 의존성|오디오·AI·스켈레톤·물리 모드와의 실제 조합은 정적 검사만으로 모두 보증할 수 없음|

현재 직접 공격 모델3개의 DDS 문자열은 모두 TTTD 자체 경로다. 이전 CP031 ARTO 시험용 staging 모드는 현재 비활성이며 해당 플러그인은 로드 순서에 없었다. 이는 ADDN을 통해 간접 로딩되는 외부 MPS까지 모두 독립화했다는 의미가 아니다. Embers XD 자체를 결함 모드로 단정하지 않는다.

## 수명·스레드·입력·저장 검토

- 워커는 입력/atomic 상태만 읽고 게임 작업을 main/UI 큐에 전달한다. 자기 자신을 즉시 재등록하는 AddTask 루프는 현행 경로에 없다.
- 충돌 훅은 원래 호출을 보존하고 atomic immutable snapshot을 사용한다. 기존 SE result-buffer ABI 및 동시 snapshot 호스트 검사를 유지한다. 실제 AE 훅 동작은 확인 필요다.
- placement/shot는 재사용 FormID와 native handle generation을 구분한다. 지연 콜백은 epoch로 구분하며 고아 자체 proxy는 quarantine한다.
- 기존 actor·배치 원본을 전용 proxy와 혼동해 삭제하지 않도록 소유권 검사를 보강했다. detach·회수·로드 정리 경로를 대조했다.
- ARTO 효과는 유한 lease/pending 시간과 소유자 정리 경로를 둔다. 홀로그램은 전용 branch/property/material을 준비한 뒤 commit하며 실패 시 원본 빔을 보여주지 않는다.
- UI 명령은 길이·문자·조건·재료를 네이티브에서 검사한다. UI JSON을 업그레이드 권위로 사용하지 않는다. PUBLIC은 DEV 명령을 컴파일 단계에서 제한한다.
- growth/skill history는 버전·길이·유한 값·투자 합계를 검사한다. 최대50P/57단계 검사를 유지한다. 정비10/40/70/100과 사거리 최종+200/최소250을 유지한다.
- 배치 JSON은 크기·깊이·숫자·좌표계 검사를 거쳐 교체한다. 거부 시 이전 정상 배치를 유지한다. 사용자 INI·배치·프로필은 업데이트에서 보존한다.

## 남은 확인 사항

1. 곡사포 간접 ADDN 자료와 외부 오디오/AI/물리 훅의 환경 의존성은 남는다. 현재 파일의 축 교정은 검증했으나 다른 MPS 공급자 변경까지 일반화하지 않는다.
2. 실제 홀로그램·충전 표시, 화염 모양, 곡사포 꼬리, 피해·XP, SE/AE 실게임 결과는 이번 정적 감사의 통과 항목이 아니다.
3. 과거 DESIGN_DIRECTION 문서는 설치 교체를 잔여시간 기준으로 설명하지만 현행 planPlacement는 설치 serial 기준이다. 이후 승인 근거 재확인 없이 게임 규칙을 임의 변경하지 않았다.
4. DEV 숙련도100 명령은 실제 ActorValue를 변경하며 최고 스킬 기록에도 반영될 수 있다. 화면 시안용 값이 아니다. 이 감사에서 저장 게임의 성장값을 임의 초기화하지 않았다.
5. 옛 approved_vfx/engine_baseline/magic_model_preflight/frost_charge_probe는 현재 plugin.cpp에 포함되지 않는다. 과거 실패 코드를 현행 경로로 오인하지 않도록 포함 관계를 기록했다.

## 증거

SOURCE_INVENTORY.json / INCLUDE_GRAPH.json / DLL_IMPORTS.txt / DEPENDENCY_PROVIDERS.json / SCRIPT_SYNC.json / RECORD_CHECK.txt 및 상위 폴더의 DIAGNOSIS·ESP_SCOPE·ASSET_VERIFICATION·POSE_CONTRACT·빌드/테스트/UI/설치 검증 결과를 함께 확인한다. 전역 환경의 Haze_Arsenal 로드 실패와 한 BSA 읽기 실패 때문에 감사 도구가 전체 모드리스트에 대해 무결성을 보장하지는 않는다. TTTD 자체 레코드 검사에서는 dangling0·missing master0·unscannable0·미바인딩0이었다.
