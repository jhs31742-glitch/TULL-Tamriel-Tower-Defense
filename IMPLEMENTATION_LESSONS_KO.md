# TTTD 구현 시행착오와 CP057 확인 기록

현재 체크포인트: 0.6.23-cp057 / 2026-11-29. 이번 사용자 플레이에서 F-G 화염 표현과 기존 공격 이펙트 정상, CTD 재발 없음이 보고되었다. evidence/CP057_FLAME_SAFETY/USER_ACCEPTANCE_20261129_KO.md와 첨부 화면을 근거로 한다. 장기/다환경 무결함을 의미하지 않는다.

| 단계 | 관찰·실패 | 수정·교훈 | 근거 위치 |
|---|---|---|---|
| CP052 | Native 입자 시스템에서 active particles=0 기록. 로드·핸들 존재가 화면 출력을 보장하지 않음 | 실제 가시 출력과 로더/파서 통과를 구분 | evidence/CP052_FLAME_AND_SETTINGS |
| CP053 | 원본 FireSpray 복원으로 출력되었으나 긴 직선 리본이 승인 F-G와 다름 | 출력 성공과 아트 승인 구분. 리본을 최종 대체품으로 사용하지 않음 | evidence/CP053* |
| CP054 | 원래 장면에서 작은 포구 메시만 활성화하고 개별 F-G 카드를 생성했으나 알파 속성 일반 복제가 공유 객체를 돌려줘 거부 | 참조 공유와 독립 복제를 실제 포인터·소유권 조건으로 구분 | evidence/CP054* |
| CP055 | 엔진 deep-copy로 독립 알파를 만들고 카드를 부착하여 출력 성공 | 확인된 생성/출력 경로를 보존하며 후속 문제만 분리 수정 | evidence/CP055_FG_ALPHA_COPY |
| CP056 | 동적 atlas UV가 일관되게 반영되지 않은 증상과 반복 타일 형태 관찰 | 32개 독립 DDS 프레임/identity UV, 일반 알파 합성. F-G 배치·수명·색 유지 | evidence/CP056_FG_FRAME_STABILITY |
| CP057 조준 | 축 기준 조준 후 총구→표적을 재계산하면 표적이 총구 뒤로 들어왔을 때 방향 역전 | 화염 표시와 피해 원뿔에 물리적 총열 +Y 방향을 공유. 84개 방향 회귀 조건 | Source/Native/turret_math.hpp, plugin.cpp, math_tests.cpp |
| CP057 CTD | TTTD ARTO/FireSpray와 애니메이션 제어기 복제 경로에서 접근 위반. 정확한 포인터 손상 과정은 미확정 | Flame 루트의 사용하지 않는 manager/BGED 연결 및 Animated/Addon BSX 비트를 제거. F-G 메시·재질·출력 코드 유지 | evidence/CP057_FLAME_SAFETY/CRASH_BEFORE, NIF_CHANGE.json, AUDIT_KO.md |
| CP057 사용자 확인 | F-G 표현 성공, 기존 공격 이펙트 정상, 해당 플레이 CTD 없음 | 사용자 확인을 새 근거로 추가하고 과거 실패/미검증 상태를 소급 변경하지 않음 | evidence/CP057_FLAME_SAFETY/USER_ACCEPTANCE_20261129_KO.md |

## 재사용할 원칙
- SOURCE/STATIC/BUILD/DEPLOY/RUNTIME/USER_ACCEPTED를 분리한다. 파싱·로그·해시만으로 화면 정상이나 CTD 해소를 선언하지 않는다.
- 성공한 충전·홀로그램·F-G 출력 경로는 보존하고 문제에 필요한 부분만 수정한다.
- 모델의 시각 노드를 정리할 때 남은 제어기/behavior 연결과 실제 활성 장면 그래프를 함께 검사한다.
- 화면 방향과 피해 방향이 서로 다른 기준점을 사용하지 않도록 한다.
- DEV/PUBLIC 빌드, 의미 있는 회귀 검사, 독립 NIF 판독, 설치 비대상/프로필 보존 및 ZIP 재개봉을 구분해 기록한다.
- 게임 실행·조작·종료는 사용자가 수행한다. 이번 기록도 사용자 보고와 제공 이미지에 근거한다.

포탑 소환 쿨타임·충전 스택·HUD 개편은 별도의 연구 제안이며 이 체크포인트에 구현된 기능으로 기록하지 않는다.
