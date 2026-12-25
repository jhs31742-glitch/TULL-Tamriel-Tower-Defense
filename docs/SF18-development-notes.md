# TTTD 1.0 (SF18) · Development notes / 개발 연구록

**Scope** — This is a retrospective on the 1.0 build. The repository's older source snapshot does not reproduce SF18. The release checklist below distinguishes automated checks from observations made during play. AE 1.6.1170 was not playtested.

이 문서는 1.0 제작 중 겪은 문제와 판단 근거를 요약한다. 저장소의 초기 소스와 이 글에서 설명하는 빌드는 시점이 다르다. 아래 파일명은 SF18 작업본을 기준으로 표기했다. 기존 기록은 [초기 시행착오](../IMPLEMENTATION_LESSONS_KO.md)와 [CP159 폭발 재생 기록](CP159_EXPLOSION_RUNTIME_SUCCESS_20261206_KO.md)에서 볼 수 있다.

## 1. 순차 충전은 표시와 실제 사용 가능 시점을 함께 바꿔야 했다

**Symptom** — Several ring segments appeared to refill together. Changing the drawing order alone left the player waiting for several charges to become usable almost at once.

사용자가 원한 동작은 빈칸이 순서대로 보이는 것과, 한 칸이 완성되는 즉시 포탑 한 기를 설치할 수 있는 것 두 가지였다. 기존 방식은 소모된 슬롯의 시간이 각각 줄었다. 여러 기를 연달아 설치하면 시간이 비슷하게 끝난다. 가장 앞선 슬롯 하나만 그려도 실제 충전 완료는 몰려서 발생했다.

SF17부터 기종마다 먼저 끝날 슬롯 하나에만 경과 시간을 쓴다. 한 프레임에 완료 시점을 넘으면 남은 시간은 다음 슬롯으로 넘긴다. 다른 기종은 독립적으로 충전된다. 회수로 한 칸을 돌려줄 때는 남은 시간이 가장 긴 슬롯부터 풀어 이미 진행한 충전을 보존한다.

| Tower | 최대 충전 | 한 칸 | 0에서 완충 |
|---|---:|---:|---:|
| Rapid | 5 | 18 s | 90 s |
| Flame | 2 | 67.5 s | 135 s |
| Long-range | 2 | 67.5 s | 135 s |
| Mortar | 2 | 60 s | 120 s |

**재현** — 연사형 5칸을 소모하고 회수 없이 18초 단위로 설치 가능 횟수를 확인한다. 54초에 3칸이 찼을 때 2칸을 사용하면 1칸이 남고 4칸이 대기한다. HUD의 완성된 칸 수와 실제 설치 허용 횟수가 같은지 비교한다. 순차 충전은 개발 중 인게임 확인을 받았다.

근거 파일 — `summon_charges.hpp`, 테스트 `SequentialSummonCharges`.

## 2. 로딩 화면에 HUD가 남는 문제

**Failure mode** — Hiding the current view does not cancel an already queued show request.

로딩 중 간헐적으로 HUD가 나타났다. 실제 발생 프레임의 원인이 하나로 확정된 것은 아니다. SF18에서는 Loading Menu가 열리면 표시 요청을 무효화하고 별도 UI 작업으로 숨긴다. 이전 상태에서 예약된 작업이 뒤늦게 실행될 수도 있으므로 표시 직전에도 조건을 확인한다. 메뉴가 닫힌 후에는 표시 가능한 상태가 300 ms 연속 유지돼야 한다. 도중에 조건이 깨지면 다시 센다.

**회귀 검사** — 로딩 중 표시 차단, 중간에 무효화된 시계, 재시작 후 299 ms와 300 ms의 경계를 각각 검사했다. 빠른 이동과 연속 불러오기 때 실제 화면에서 한 프레임이라도 노출되는지는 별도 실기 확인 대상이다.

근거 파일 — `plugin.cpp`, `hud_load_gate.hpp`, `hud_settings_tests.cpp`.

## 3. 전술 입자와 함선 소환

**Design choice** — Recall converges on the player. Redeployment emits vertical particles from the relocated towers. Both use projected world positions.

회수는 먼 포탑이나 계단 위 포탑까지 다뤄야 했다. 화면에 고정한 출발점은 카메라가 움직이면 어긋난다. 포탑 위치에 높이 오프셋을 더해 화면으로 투영하고, 1인칭에는 3인칭용 신체 좌표를 보내지 않는다. 재배치는 바닥에서 방사형으로 터지는 시안이 폭죽처럼 보여 포탑 중앙의 세로 입자로 바꿨다. 회수와 재배치 입자는 플레이 중 관찰됐다.

함선 전체의 투명도를 바꾸는 초기 연출은 출현 순간을 감추지 못했다. 함체 길이 방향을 24구획으로 나누고 중앙에서 양끝으로 공개 시점을 달리했다. 청백색 이중 마법진과 주황색 입자가 선체 경계를 드러낸다. 여기서 24는 연출 구획 수다. EX 공학대의 복원 구획은 18개다.

근거 파일 — `tactical_fx.inl`, `ex_assembly.hpp`, `ex.inl`.

## 4. 8연 유성의 궤적과 실제 타격

**Observation** — A visible explosion establishes that the effect played. It does not establish how many enemies took damage.

8발이 모두 같은 높이에서 대기하는 안은 발사 흐름이 끊겨 제외했다. 각 발이 약 0.9초 동안 수직 상승하고, 갑판보다 낮은 목표에는 선측으로 돌아 내려간다. 연기는 직선 한 덩어리 대신 시간에 따라 흩어지는 입자로 궤적을 보여 준다.

비행 시간이 6초를 넘으면 해당 유성을 종료한다. 가까운 곳에 폭발이 겹치면 추가 시각 효과를 제한하지만 피해 처리는 별도로 수행한다. 직격과 주변 피해를 구분한다. SF18의 주변 피해 후보에는 거리 280 미만과 시야 검사가 적용된다. 전달하는 기본값은 `50 × (1 − 거리 / 280)`이며 최종 체력 감소량과 구분한다. 드래곤 처치와 경험치 획득은 플레이 중 관찰됐다. 폭발이 보였다는 보고만으로 주변 개체별 피해량을 확정하지 않았다.

**검증 방법** — 주포·보조포의 동시 타격을 통제한 뒤 직격 대상, 반경 안의 다른 적, 차폐물 뒤의 적, 반경 밖의 적을 구별한다. 같은 폭발의 `METEOR`와 `METEOR_SPLASH` 대상 및 전후 체력을 비교한다.

## 5. EX 복원과 탐사 확률

**Design choice** — Both routes now use one 60-second period. Compare expected rewards over equal periods.

성장 포인트 50점을 사용한 뒤 외곽 17개 구획을 각 5,000골드에 복원하고 인공태양에 15,000골드를 쓴다. 실제 골드 차감량을 확인한 다음 구획을 완료 처리한다. 정상 소환은 등장 6초, 활동 60초, 퇴환 4초이며 퇴환 완료 후 600초 대기가 시작된다.

항로별 주기가 달랐던 시안에서는 한 번의 확률과 같은 시간 동안의 획득량을 함께 비교하기 어려웠다. 두 항로의 주기를 맞추고 현재 선택한 항로의 수치에만 강조색을 넣었다.

| 60초당, 적재 여유가 있을 때 | 일반 보장 추첨 | 고급 | 희귀 | 전설 |
|---|---:|---:|---:|---:|
| Surface / 표층 | 3회 | 40% | 3% | 0.5% |
| Deep / 심층 | 1회 | 17% | 12% | 3% |

추가 등급은 각각 별도로 추첨한다. 표층 고급 40%는 등급 전체의 확률이다. 등급 내 4종 중 한 품목은 10%다. 적재 한도 1,500은 품목별 무게의 합이다. 항로를 바꾸면 진행 중인 주기만 초기화된다. 회수 시 실제로 지급한 수량만 차감한다.

근거 파일 — `progression_panel.inl`, `ex.inl`, `expedition.hpp`, 테스트 `ExpeditionCargo`.

## 6. SF18 release checks / 배포 검증

- **Native tests** — SF18 기록에서 14개 중 14개 통과. 충전, 로딩, 전술, 드래곤 추적, 다국어 데이터, 원정 적재 검사를 포함한다.
- **Installer** — 한국어·영어 × 드웨머·네이비·레드 6개 조합을 가상으로 구성했다. 조합별 ESP 1개, 공통 DLL, UI 파일 일치와 지정된 DEV 명령·버전 문자열 제거를 검사했다. 영어 요구 조건에 한국어 ‘퍽’이 남거나 ‘1 towers’가 표시되는 사례처럼 동적으로 합쳐지는 문구도 점검 대상이다.
- **Runtime** — SE 1.5.97은 개발 중 플레이 테스트 환경이다. AE 1.6.1170은 로더에서 허용하지만 실제 플레이는 검증하지 않았다. 다른 버전과 VR은 대상이 아니다. 자동 검사 통과가 모든 설치 조합의 게임 실행을 보장하지 않는다.
- **Archive** — `[TULL] Tamriel Tower Defense - 1.0-SF18.zip` · 422,785,965 bytes · SHA-256 `59c1d06f2d941be9fe1dd1d7d6ec19feb401195081fe2708c36bbcf00f1bf840`.

## 다음 검증에서 확인할 질문

1. 충전 도중 회수와 재설치를 반복해도 완성된 칸 수와 실제 설치 횟수가 일치하는가?
2. 로딩이 연이어 시작될 때 직전의 표시 요청이 새 화면에 나타나는가?
3. AE 1.6.1170에서도 공학대 인증부터 EX 소환, 저장·불러오기까지 같은 결과가 나오는가?
