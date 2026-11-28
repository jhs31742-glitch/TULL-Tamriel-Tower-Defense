# TTTD 0.5.1-cp015 · 설치 CTD 수정 후보 / 2026-11-20

## 사고 대조
- 사용자 사고: 2026-11-20 17:53:16.997, 포탑 설치 직후.
- SkyrimDiag: SkyrimSE.exe+6EDFC2, RCX=0, [RCX+1F0] 읽기 예외. 스택/레지스터에 TTTD 포탑 NPC827, 연사형 ACTI 및 MovementControllerNPC가 등장.
- TTTD: 17:53:16.969 DEPLOY_IMPACT accepted=true → .974 PROXY_SETUP dispatch failed(3개 모두 false) → .975 DEPLOY_REJECT combat proxy failed. 그 직후 사고.
- 직접 예외는 게임 본체의 null 읽기. TTTD 전투 액터 초기화·조기 제거 경로가 유력 원인 후보. 정확히 어느 내부 필드가 null이었는지는 확정하지 않음.
- UFGNative는 원시 스택 스캔의 낮은 신뢰도 후보다. 이번 사고의 원인으로 단정하거나 해당 모드를 변경하지 않았다.
- 같은 실행에서 PANEL_ESCAPE native UI-task fallback 및 WRENCH_SWING 2건은 실제 로그로 확인. 게임 입력 복구/스패너 정비 성공까지 입증한 것은 아님.

## CTD 대응
1. NPC827의 Class=null, Height=0, SpeedMultiplier=0인 불완전한 기본 데이터를 제거. 바닐라 비템플릿 드웨머 구체 NPC023A97에서 Configuration/Class/PlayerSkills/체형/음성/갑옷/전투 기본값을 명시적으로 복사. Height1, Speed100, Class090358, TemplateFlags0, Template없음. 적대 세력은 복사하지 않았고 기존 플레이어 세력을 유지.
2. 일반 참조 생성 헬퍼로 NPC를 즉시 만들고 조작·제거하던 경로를 폐기. 기존 Quest803의 TTTDController.SpawnCombatProxy를 통해 바닐라 Papyrus PlaceAtMe로 생성. 이동 제한/팀원/투명화 후 새 native AcceptCombatProxy로 인계.
3. 등록 FormID/핸들/해당 설치 요청 확인 후 메인 태스크에서 추적. 3D·currentProcess·충돌체 준비 전 체력/렌더/물리 조작을 대기. 요청 중 타임아웃·늦은 응답·로드 세대 변경을 구분. 초기화 명령 실패 즉시 미완성 actor를 제거하던 CP014 경로 없음.
4. 도발도 미바인딩 Actor 스크립트에 직접 VM 호출하지 않고 바인딩된 Controller의 TauntCombatProxy에서 StartCombat 호출.

## 적대 NPC만 물리 충돌
- 기존 0.1초 적 위치 보정/SetPosition 경계 코드를 제거했다.
- SDK bhkCollisionFilter의 hkpCollidableCollidableFilter 보조 vtable[1], IsCollisionEnabled slot1에 원래 호출을 연결하는 훅1개. SE/AE용 SDK VariantID를 사용하며 실제 보조 vtable 주소를 확인한 뒤 설치한다. SE 전용 주소/오프셋 추가 없음.
- 포탑 capsule ↔ 적대 NPC capsule은 충돌 허용. 플레이어/동료/비적대 NPC/포탑끼리는 통과. 무관한 물리쌍·투사체 등은 기존 필터로 전달.
- 메인 스레드가 collider 주소/적대 여부를 스냅샷으로 발행. 물리 콜백은 불변 스냅샷만 읽으며 Actor·월드·VM을 조회/변경하지 않음. 기존 필터 포인터는 패치 전에 atomic으로 발행하고 미준비 폴백도 보호.
- 최대3개 포탑용 기존 전투 액터 사용. 모든 NPC의 레이어나 글로벌 충돌 매트릭스는 변경하지 않는다.
- 상대 판정 대칭/적대 허용/플레이어·아군 제외/미확인 캐릭터 통과/무관한 충돌 보존 단위검사 통과. 실제 게임의 broadphase/캐시/AI 접근/피격은 사용자 검증 대기.

## 예상 착탄지점 원
- 설치 주문을 손에 장착하고 무기를 꺼낸 상태에서 카메라 중앙 조준선을 지면까지 raycast. 물/캐릭터/벽/급경사 등은 표시 제외.
- 설치와 같은 adjacentPlacement 함수를 공유해 기존 포탑과 겹치는 경우 옆의 후보 지점으로 표시. 지면 기울기에 맞춘 반경90units의 원을 32개 월드 점으로 계산하고 카메라 투영으로 HUD에 표시.
- 청록색=지면·공간 후보 있음, 붉은색=인접 설치 공간 없음. 메뉴/수납/다른 장비 상태에서는 숨김. 미리보기용 액터/이펙트를 반복 소환하지 않음.
- 화면 UI로 투영하는 방식이며 지면 데칼이 아니다. 손에서 발사되는 실제 투사체와 카메라 조준선 사이의 시차, 좁은 틈/장애물/3인칭 조준 보정은 게임에서 확인 필요. 화면 밖으로 원이 잘리면 숨김.

## 청사진
- 게임의 SVG 색/paint 표시 경로는 금색 결과를 냈지만 원본 SVG의 배경은 #0b2847이었다. 정확한 렌더러 내부 원인은 미확정.
- 원본 벡터 도면4종을 resvg로1100×1100 PNG로 미리 렌더하여 게임과 편집기에서 사용. 원본 SVG와 실제 모델 이미지 보존.
- 청사진은 확대 transform을 해제하고 contain/중앙 정렬해 도안 전체가 보이도록 수정. 실제 모델 확대 설정은 유지.
- 브라우저에서 PNG 로드/색/transform none/filter none 및1280×720 전체 배치 확인. 인게임 색상 확인은 사용자 검증 대기.

## 확인 수준
SOURCE: CP015 실제 DLL/PEX/ESP/UI 구현.
BUILD: DEV/Public Release 빌드, Papyrus Controller/Native 컴파일 통과.
TEST: CTest 각1/1, 기존 회전/탄도/성장/런타임 검사와 새 충돌 관계 검사 통과. HUD 데이터·HP·원 좌표 전달/색/숨김 테스트 통과.
STATIC: 대상 ESP 오류/미연결 스크립트 속성 검사0건. 신규 PNG헤더/크기 확인. Public DLL에서 DEV명령7종 부재 확인.
DEPLOY: 기존 MO2 DEV 폴더 갱신. ESP명 TULL Tamriel Tower Defense.esp 유지. 모드 활성/로드오더/다른 모드/세이브는 변경하지 않음.
RUNTIME: CP015 게임 실행/재현 검증 미완료. MO2 UI 실행 요청은 실제 Skyrim 시작으로 이어지지 않았고 이전 사고 로그의 시각은 유지됐다. 이후 사용자가 직접 인게임 검증하겠다고 지시하여 추가 실행 중지. CTD 해결·실제 접촉 성공으로 판정하지 않음.

## 사용자 게임 확인 순서
1. 패널 하단0.5.1-cp015 확인. 청사진4종 청색·도안 잘림/수령 이미지 전환 확인.
2. 주문 장착/꺼내기: 바닥에 원 표시, 벽/물/수납/패널에서 숨김. 조준 원과 실제 설치 위치 비교.
3. 연사형1기 설치: 10초 이상 잔존/회전/공격까지 CTD 여부 확인. 로그에 PROXY_REQUEST queued=true → PROXY_ACCEPT actor=FF... → PROXY_READY가 순서대로 있어야 한다.
4. 플레이어·동료·아군 통과, 적대 NPC의 접근 차단/공격/내구도 감소/파괴 확인. COLLISION_HOOK 및 COLLISION_PAIRS hostileAllowed/friendlyDenied 로그는 필터 호출 증거이며 실제 육안 접촉의 대체 증거가 아니다.
5. 스패너 평타/강타/정비 회복과 전체 능력, 다른3종, 양손 인접 설치/상한 교체를 확인.
6. 실패 시 마지막 행동/시각과 TTTDNative.log, 새 사고 보고서·덤프를 보존. 저장·로드 잔존 동적 참조와 다른 AE 버전은 아직 별도 검증 범위.

## 로그 위치와 롤백
로그: C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log
백업: evidence/CP015_SPAWN_CTD_COLLISION/INSTALLED_BEFORE (CP014 전체)
게임 종료 후 같은 상대경로에 백업 파일을 복원. CP015 추가 청사진 PNG는 미참조 상태로 남아도 원본 파일 동작을 바꾸지 않는다. 새 게임 실행은 사용자가 진행한다.
