from pathlib import Path
import json, hashlib, difflib
r=Path('G:/SkyrimDev/TTTD'); e=r/'evidence/CP024_COMBAT_CORE'
b=json.loads((e/'BALANCE_AFTER.json').read_text(encoding='utf-8-sig'))
old=json.loads((r/'handoff/CP023_BALANCE_CHAT/TTTD_balance_baseline.json').read_text(encoding='utf-8-sig'))
assert b['fullPointCost']==50 and b['totalPurchases']==57
assert b['totalMaterials']==[130,114,120,76,13050]
assert old['upgrades']==b['upgrades'] and old['totalMaterials']==b['totalMaterials']
assert (r/'Source/Native/runtime_policy.hpp').read_bytes()==(e/'NATIVE_BEFORE/runtime_policy.hpp').read_bytes()
names=['연사','방사','장거리','박격포']; lines=[]
for k,p in enumerate(b['profiles']):
 for stage,m,rank in [('초기',1,0),('중간 가정',2,1),('완성',3,3)]:
  damage=p['baseDamage']*(1+.1*rank)*m
  rate=p['rate']*(1 if k==1 else 1+.08*rank)
  dps=damage*6/7 if k==1 else damage*rate
  hp=(p['health']+50*rank)*(1+.1*rank)
  lines.append(f'| {names[k]} | {stage} | {damage:.3f} | {rate:.3f} | {dps:.3f} | {p["range"]*(1+.1*rank):.1f} | {hp:.1f} |')
table='\n'.join(lines)
review=f'''# CP024 승인 밸런스 소스 대조 및 적용 보고

## 권한과 판정
첨부 명세는 최초 읽기 전용 요청이었다. 이후 사용자가 우선 검토 항목의 실제 적용을 명시했고, 추가 질문에 “확정·선택값도 모두 적용”으로 응답했다. 이에 아래 값은 구현 승인된 값이다. 첨부 원문을 임의로 전면 구현 권한으로 간주한 것이 아니다.

RESULT=PASS_SOURCE_BUILD_REVIEW_RUNTIME_PENDING
SOURCE_MODIFIED=YES / BUILD=RUN / DEPLOY=별도 RESULT.json 참조 / SAVE_MODIFIED=NO
FULL_POINT_COST=50 / PURCHASE_COUNT=57 / FIRST_ERROR=NONE_STATIC
런타임 VFX·AI·명중률·다른 DLL과의 호환성은 RUNTIME_QA_REQUIRED다.

## A/B. 현재 소스와 변경표
단위: 거리=게임 units, rate=발/초(방사는 펄스/초), HP=기본 내구도. 피해는 숙련0/0·사용자100%·미정비 기준 명목값이다.

| 항목ID | 의미 | CP023 | 승인값 | 구현 위치 | 상태/위험 |
|---|---|---:|---:|---|---|
| rapid_damage | 발당 물리 | 10 | 7 | turret_profiles.hpp | USER_CONFIRMED, APPLIED |
| rapid_range | 기본/완성 | 2200/2860 | 700/910 | turret_profiles.hpp → growth::profile | 후보 후 명시 승인, APPLIED |
| flame_range | 피해 거리 기본/완성 | 900/1170 | 700/910 | turret_profiles.hpp → flamePulse | 후보 후 명시 승인, APPLIED |
| flame_hp | HP | 1000 | 1200 | progression.hpp::durability | USER_CONFIRMED, APPLIED |
| flame_taunt | 기본/완성 반경 | 900/1170 | 900/1170 | progression.hpp::tauntRange | UNCHANGED 수치; 탐색은 사격 독립 |
| long_damage | 발당 냉기 | 19.8 | 90 | turret_profiles.hpp → LaunchData.power | 선택 후 명시 승인, APPLIED |
| long_rate | 발사 빈도 | 1 | .35 | profile → cooldown=1/rate | 선택 후 명시 승인, APPLIED |
| long_range | 기본/완성 | 3300/4290 | 1230/1599 | growth::profile | 후보 후 명시 승인, APPLIED |
| mortar_damage | 발당 화염 | 20 | 44 | profile → LaunchData.power | 후보 후 명시 승인, APPLIED |
| mortar_rate | 발사 빈도 | .8 | .6 | profile → cooldown | 후보 후 명시 승인, APPLIED |
| mortar_range | 기본/완성 | 2640/3432 | 1050/1365 | growth::profile | 후보 후 명시 승인, APPLIED |
| mortar_min | 표적 선정 최소 수평 거리 | 480 | 350 | mortarMinimumRange → valid/rangeOverlay | 후보 후 명시 승인, APPLIED |
| mortar_hp | HP | 350 | 260 | durability | 선택 후 명시 승인, APPLIED |

연사6발/초·HP300, 방사활성18/초·4펄스·3초/0.5초, 장거리HP220, 포탑별 피해/속도/거리 강화, 공용 내구도·정비 공식은 유지했다. 연사형 사거리 기준 대비 표시 %의 분모는 새 기본700에 맞춰 갱신했다. UI 승인 배치·휠 위치는 변경하지 않았다.

## C. 계산 경로 및 제약
- 성장 수치: Source/Native/turret_profiles.hpp, progression.hpp. 실제 사격: plugin.cpp::tick. 발당 피해는 profile.baseDamage × 숙련배율 × 정비배율 × 설정배율이다. 마법 LaunchData.power는 이를 유효 원본 magnitude로 나눈다. 연사는 runtime.weaponDamage에 기록한다.
- 장거리 SPEL812 원본 주 피해75와 둔화50/3초는 수정하지 않았다. MGEF80F를 찾아 주 피해 magnitude75를 분모로 사용한다. 90 적용은 원본 SPEL을90으로 바꾼 결과가 아니다. 같은 주문의 둔화 magnitude에 power가 미치는 엔진 효과는 기술 QA 대상이며 ‘실제 둔화50% 보장’으로 보고하지 않는다.
- Long PROJ80C 속도1800은 유지했다. 프로필40000을 실제 속도로 사용하지 않는다. 이동 예측은 PROJ 실제 속도 기준이다. 박격포는 limitedLob의45~60도·3000이하·10초이하 가드를 유지한다. 비행 중 목표의 방향 전환은 예측으로 보장할 수 없다.
- 방사 피해700과 도발900은 별개다. 도발은 전방 원뿔 밖도 탐색하며 .5초마다 독립 실행한다. 적별 재요청 최소2초 제한, StopCombat→StartCombat 경로, .4초 후 실제 currentCombatTarget 확인 로그를 추가했다. 강제 스크립트 AI·드래곤·다른 AI 모드가 다시 덮어쓰는 경우까지 전환을 보장하지 않는다.
- 박격포 최소350은 신규 표적 선정에만 적용한다. 이미 발사된 탄의 폭발 피해를 근거리에서 제거하지 않는다. SPEL813 Area15, profile.explosionRadius180은 보존했고 동일 단위라 단정하지 않는다. 실제 EXPL/Area 중복·범위 및 벽 너머 피해는 RUNTIME_QA_REQUIRED다.
- 사거리 원은 base 높이의 수평 원, 표적 유효성은 액터 기준점의 3차원 거리다. 이전 큰 원은 기존2200~4290값을 그렸으므로 단순 인식거리와 혼동할 수 있다. 원 안이어도 벽·고도·회전/충전·곡사 도달 조건 때문에 발사하지 않을 수 있다. 원을 실제 명중 보장선으로 해석하면 안 된다.
- 정비는 수명 갱신 및 +30~60%/20~35초, 개별/전체60초 독립, 회복0/30/60/90%, 갱신형 중첩, 설치 serial 보존이다. 장기 운용을 금지하지 않았다.

## D. 명목 성능 검산
초기=숙련0/0·강화0. 중간은 비교 가정(기본숙련50/50·피해/속도/거리/공용내구도 각1단계)이며 특정 포인트 투자 순서의 최적 빌드가 아니다. 완성=숙련100/100·각3단계. 사용자설정100%, 미정비. 방사 피해 열은 활성 DPS, DPS 열은3/3.5 주기 평균이다.

| 종류 | 단계 | 발당/방사활성 피해 | rate | 평균 명목 DPS | 사거리 | HP |
|---|---|---:|---:|---:|---:|---:|
{table}

완성+정비60% 명목DPS: 연사324.9792 / 방사96.2743 / 장거리243.7344 / 박격포204.27264. 첨부 표의 반올림값과 일치한다. 실효 피해, 저항, 첫 발 지연, 회전 대기, 비행, 오버킬, 폭발 적중 인원은 포함하지 않은 이론값이다.

## E. 구매·저장 호환성
BALANCE_AFTER.json은 실제 C++ exporter의 출력이다. CP023 원본과 upgrades 배열(각 ID·단계·포인트·조건·현재 퍽·재료) 전체 동일을 검사했다. 재료 합계130/114/120/76/13050, 정확히50P·57회다. 상태구조112bytes 및 저장 버전3, 투자 원장과 최고 기본 숙련 기록은 바꾸지 않았다. 포인트 환급/자동 초기화/재구매를 추가하지 않았다.
기존 세이브는 원래 로드 때 현 세션 포탑을 정리하는 WORLD_RESET 동작을 유지하고, 새 설치가 새 프로필을 사용한다. 사용자가 아직 게임을 실행 중이면 DLL은 다음 프로세스부터 적용된다. 실제 세이브 파일은 수정하지 않았다.

## F. 다음 QA
1. 네 종류 초기/완성 표시와700/700/1230/1050 최대거리, 박격포350 사각지대, 장거리 실제 발사 간격 및 피해를 측정한다. 50P·57회 완료 및 기존 투자 보존을 확인한다.
2. 전/후/좌/우의 적, 화염700 밖~도발900 안의 적, 3기 혼합 포탑, 재도발 및 철거 후 AI를 확인한다. TAUNT_RESULT=true와 실제 피격 대상은 별도 관찰한다.
3. 효과·광원·명중·스패너·면역을 아래 COMBAT_AUDIT_KO.md 절차로 확인한다. 기술 실패를 추가 DPS/HP로 보상하지 않는다.
'''
(e/'BALANCE_REVIEW_KO.md').write_text(review,encoding='utf-8')
diff=[]
for folder,label in [(r/'Source/Native','NATIVE_BEFORE'),(r/'Source/Scripts','SCRIPTS_BEFORE')]:
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  prior=e/label/p.relative_to(folder)
  if prior.exists() and prior.read_bytes()==p.read_bytes():continue
  diff.extend(difflib.unified_diff(prior.read_text(encoding='utf-8-sig').splitlines() if prior.exists() else [],p.read_text(encoding='utf-8-sig').splitlines(),fromfile=str(prior),tofile=str(p),lineterm=''))
(e/'SOURCE_DIFF.patch').write_text('\n'.join(diff)+'\n',encoding='utf-8')
print('PASS 50 points / 57 purchases / complete upgrade and material schedule unchanged; reports written')
