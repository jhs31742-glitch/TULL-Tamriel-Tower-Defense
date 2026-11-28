# TTTD 경제 재설계 CP025 결과

## 범위와 권한
첨부 기준은 CP023이지만 실제 개발·설치 기준은 CP024다. CP024에서 전투 수치만 바뀌었고 구매표는 CP023과 동일했으므로 충돌 없이 경제 부분만 수정했다. 사용자가 “이미 구매한 업그레이드 단계 유지 … 크게 신경쓸필요없다”로 우선순위를 정했고, 이후 “그렇게 쭉 진행해”로 검증된 후보의 DEV 반영을 지시했다. 별도 저장 이관·환급·소급 청구·원장 초기화를 추가하지 않았다. 게임은 실행하지 않았다.

## 확정값 및 검산
```text
TTTD_ECONOMY_REDESIGN
BASELINE_SPEC=0.5.8-cp023
BASELINE_ACTUAL=0.5.9-cp024
CANDIDATE=0.6.0-cp025
SPEC_STATUS=USER_CONFIRMED
PURCHASES=57
PAID_STAGES=50
ZERO_POINT_STAGES=7
FULL_POINT_COST=50
DWEMER_INGOTS=73
IRON_INGOTS=118
STEEL_INGOTS=103
CORUNDUM=42
SEPTIMS=21750
PERK_NONE=19
PERK_STEEL_SMITHING=10
PERK_DWARVEN_SMITHING=12
PERK_ENCHANTER=16
DATA_CHECK=PASS
PERK_CHECK=PASS_SOURCE_AND_CORE
PURCHASE_ATOMICITY=NOT_RUN_ENGINE_INVENTORY
SAVE_COMPATIBILITY=NOT_VERIFIED
REGRESSION=PASS_STATIC_CORE_UI
SOURCE_MODIFIED=YES
BUILD=PASS_DEV_AND_PUBLIC
DEPLOY=PASS_USER_CONTINUE_AUTHORIZED
RUNTIME_QA=NOT_RUN
FIRST_ERROR=NONE
```

사용자 확정 원문 USER_CONFIRMED_SPEC.txt에서57개 고유 ID/단계 행을 읽어 SPEC_STAGES.json과 C++ economy_schedule.hpp로 생성했다. 실제 C++ offer 함수를 사용하는 TTTDBalanceExport 출력 BALANCE_AFTER.json을 원문표의 포인트·5재료·합산/개별 숙련·퍽과57/57 비교했다. 합계만 맞추고 세부 표를 대체하지 않았다. 피해/속도/사거리·HP 프로필은 CP024 exporter와 완전히 동일하다.

## 구현 위치
- Source/Native/economy_schedule.hpp: 확정57단계의 개별 비용 및 조건 정본. 모든 단계 비용에 rank+1을 다시 곱하지 않는다.
- progression.hpp::offer: 기존 ID·단계·수령/해금 관계·점수 정책은 유지하고 새 테이블을 조회한다. canBuy 및 commit의 구매 판정·원장 처리 방식을 유지한다.
- progression_panel.inl: 동일 offer로 UI와 실제 구매를 판정한다. 강철 제련 퍽 이름을 추가했다. 구매 실패 시 재화 차감 전 반환, 재료 지불/읽기확인/실패복구 코드 payMaterials는 이전과 동일하다.
- panel-preview.js: 과거 gear/cog/gyro를 금화로 대충 환산하던 시안 값을 제거했다. 확정 테이블로 실제 구매 UI 미리보기를 동기화했다. panel-i18n.js에는 Steel Smithing 이름만 추가했다. UI 구조와 휠 위치를 변경하지 않았다.

## 퍽 및 구매 조건
강철 제련0CB40D / 드웨머 제련0CB40E / 마법부여사0BEE97:Skyrim.esm. houseCARL 실제 winner를 읽었다. 강철은 USSEP, 드웨머는 Skyrim.esm, 마법부여사는 Ordinator의 ORD_Enc00_EnchantingMastery_Perk_00_WasEnchanter(화면 이름 ‘마법부여 훈련’)가 공급한다. 현재 보유 HasPerk(기본 ID) 방식은 기존 TTTD와 동일하다. 마법부여사 추가 등급/전용 퍽/다른 FormID 대체나 퍽 레코드 수정을 하지 않았다. NextPerk의 상위 등급만 갖는 타 퍽 개편 모드까지 자동 동등 처리하지 않는다.

설치3기: 합산110 AND 제련45 AND 마법부여35 AND 현재 드웨머제련. 방사해금45, 장거리90+마법부여사, 박격포125+드웨머제련. 0P여도 재료·금화·수령·숙련·퍽 조건을 검사한다. 합산 숙련만 만족하거나 퍽 없이 재료만 가진 경우 차단한다. 업그레이드 효과 계산은 구매 당시의 기록을 사용하며 매 틱 퍽을 재검사하는 기능을 추가하지 않았다. 구매 숙련은 기존 정책인 기록된 최고 기본 숙련, 퍽은 구매 시점의 현재 보유다.

## 검증과 한계
DEV/PUBLIC 빌드 및 각각 CTest3개 통과. 새 Economy57Stages 검사는57개 단계의 요구별 실패, 자원별1개 부족, 퍽 부재, 개별/합산 숙련 경계, 설치3기 AND 경계, 설계 해금45/90/125, 정확한 전체 자원으로57회 완료, 잔여0P에서 수명0P 구매, 최대 단계 재구매 거절을 검증한다. 거절 시 코어 원장이 불변임을 확인했다. 기존 상태구조112bytes·저장 버전3·최고 숙련 기록·기존 마이그레이션 코드는 보존했고 새 호환성 작업은 늘리지 않았다.

브라우저에서57개 행의 비용·포인트·퍽·구매 가능 상태를 확인하고 강철 제련 툴팁을 실제 표시해 STEEL_PERK_REQUIREMENT.png로 보존했다. 설치3기44/66 차단 및45/65 허용도 확인했다. 실제 Skyrim 인벤토리 RemoveItem/AddObjectToContainer의 원자성·실패복구는 게임에서 실행하지 않았으므로 PASS로 올리지 않는다. 실제 세이브/코세이브도 읽거나 수정하지 않았다.

CP024 plugin.cpp는 버전0.5.9→0.6.0 이외 바이트 수준 텍스트가 동일하고, 전투·이펙트·스패너·방어·사거리·휠·설정·SE/AE 정책 소스는 동일 해시다. ESP/PEX도 동일하다. CP024 VFX 미검증 상태는 경제 변경으로 해결 판정되지 않는다. DLL은 DEV/PUBLIC 두 구성 모두 SE1.5.97/AE1.6.1170 허용 정책을 유지한다. 실제 AE 실행은 미실시다.

## 설치 및 롤백
실제 반영 파일은 RESULT.json의 plannedInstalledChanges 참조: DLL, panel.html, panel-preview.js, panel-i18n.js, CP025 릴리스 노트, meta.ini 버전. 개인 TTTDSettings.ini·ESP·PEX·메시·텍스처·휠 파일·프로필·로드오더는 보존한다. INSTALLED_PRE_SHA256.json/INSTALLED_POST_SHA256.json 및 PACKAGE_MANIFEST.json으로 확인한다. 패키지에는 개인 INI를 포함하지 않는다.

롤백: 게임을 종료한 상태에서 INSTALLED_BEFORE의 DLL·위 UI3개·meta.ini를 기존 DEV 폴더의 같은 상대 위치로 복사하면 CP024로 돌아간다. 개인 INI는 롤백 대상에서 제외한다. 새 릴리스 노트는 게임 기능을 소유하지 않으므로 남겨도 된다. 배포 이전의 모든 Native/Data 소스는 NATIVE_BEFORE/DATA_BEFORE에 보존했다. 삭제·투자 초기화·세이브 복구는 필요하지 않다.

## 게임 QA 질문 3개
1. 지정된 퍽이 없을 때 조건 표시와 구매 차단이 일치하고 재료·셉팀·포인트가 그대로인가?
2. 설치3기의 세 숙련 조건과 퍽, 0P 설계 해금의 자원 차감이 실제 인벤토리에서도 정확한가?
3. 구매57회 완료 시 총50P·73/118/103/42/21750만 소비되며 CP024 전투·정비·휠 동작이 유지되는가?

