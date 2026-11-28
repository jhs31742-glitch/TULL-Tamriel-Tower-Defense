# CP024 전투·VFX 감사 및 QA 인계

## VFX / 이동 광원
사용자 CP023 게임 QA 실패를 유지한다. 당시 TTTDNative.log의 MAGIC_MODEL_PREFLIGHT는 4종 모두 error=1/root=false였고 magic projectile은1.5초 후에도 no3D/livingTime0/distanceMoved0/queued=true 상태였다. 피해 관찰만으로 발사·이펙트 성공으로 간주하지 않는다.

보존된 이전 SE CTD 덤프 및 현재 stock SE exe/Address Library를 대조했다. LOADING_DISASSEMBLY.txt는 **새 CP023 실행 덤프가 아니다**. DemandEntry에 meshes\ 경로 구성 단계가 존재한다. 기존 사전 로딩 인자의 meshes\ 접두어를 제거해 ESP Model.File과 동일한 상대 경로로 통일했다. 연사 모델을 같은 API의 정상 대조군으로 추가했다. 사전 로딩은 최초 사격 직전뿐 아니라 첫 마법 포탑 설치 때 실행해 원본 모델을 보유한다. 이것이 큐 정체 전체의 단일 원인으로 런타임 입증된 것은 아니다.

PROJ80B/80C/80D Light가 모두 null인 것을 houseCARL로 확인하고 TTTD 전용 LIGH82C(화염)/82D(냉기)를 새로 생성·연결했다. 반경240의 비그림자 포인트 광원이며 타 모드의 vanilla light override를 수정하거나 CS 설정을 바꾸지 않았다. 과거 CP009에서 제거한 muzzleFlash는 복원하지 않는다. 비행 광원과 muzzle flash를 구분한다.

TOAM 비교: BasicAttackMagic/src/Arcana/ArsenalFeatures.inl::Launch는 caster source와 명시된 origin을 사용한다. BeamPresentation.inl은 별도의 ARTO/풀/수명/실제 모델 획득을 사용한다. VFX/EngineCircle.cpp::ResolveForms의 preflight가 meshes 접두어를 쓰는 점도 확인했으나, 그 코드를 성공 사례로 단정해 그대로 복사하지 않았다. 기존 소유자 Projectile에 임의의 별도 피해나 가짜 HUD 빔을 덧붙이지 않았다. 비동기 큐 포인터 제거·kInited 강제 설정·이중 PostLoad3D 같은 검증되지 않은 메모리 조작을 추가하지 않았다.

**VFX=CORRECTION_CANDIDATE / VISIBLE_PIXELS=UNVERIFIED / QUEUE_STALL_ROOT_CAUSE=NOT_FULLY_CONFIRMED.** 새 로그에서 relative-path preflight와 연사 대조군, PROJECTILE_MODEL의 실제 3D/이동 및 화면을 함께 봐야 한다. 다시 실패하면 ‘빛만 없는 현상’과 ‘투사체 초기화 정체’를 나눠 확인한다.

## 스패너 / 다른 DLL
참조 소스(변경하지 않음):
- PathOfTULLBUNG/src/DamageRules.h::ApplyResolvedHealthDamage는 ActorValueOwner::ModActorValue(kDamage,kHealth,-damage).
- SexLabLifetimeProgression/evidence/CHECKPOINTS/TDS_106_HUD_BOOTSTRAP_R1/src/EngineEffectsNative.h는 PlayerCharacter primary104 및 secondary ActorValueOwner[5]06. 이는 **보존된 TDS1.0.6 소스 스냅샷**이며 현재 DLL과 동일 빌드라고 단정하지 않는다.
- TULLMagickaBlade-Public/src/Plugin.cpp::ProcessHitData는 특정 인챈트 검증 후 DamageActorValue를 호출한다. 해당 소스의 SE6인자/AE2인자 호출 계약을 구분하고, 같은 melee 콜사이트의 기존 E8 체인을 감싸는 한정 스코프를 추가했다. 이전 함수의 실행 가능 메모리·E8 opcode를 검증하고 인자/HitData는 그대로 전달한다. 알려지지 않은 패치는 건드리지 않는다.

기존 Character HealthDamage104 체인을 보존한다. TTTD 프록시로 향하는 플레이어 스패너 스윙의 일반 피해를0으로 통과시키고, 논리 타격당0~1 직접 피해를 별도 승인된 경로로 적용한다(1HP 미만으로 낮추지 않는다). 정상 정비/쿨다운과 독립이고 강타는 철거가 우선이다. 동기 엔진의 적 피해는 승인 스코프를 통해 원래 체인으로 전달한다.

Character ActorValueOwner[5]06의 실제 대상 vptr 일치 확인 후 추가 가드를 설치한다. **플레이어 스패너→소유 포탑의 melee 이벤트 체인을 처리하는 동기 호출 안에서만** 해당 대상의 승인되지 않은 음수 Health kDamage를 제한한다. 스윙1초 전체에 걸쳐 모든 포탑의 외부 AV 피해를 막는 초안은 폐기했다. 정상 적 공격에는 그 스코프가 없으므로 원래 체인을 보존한다. 원시 메모리 쓰기/이벤트 밖의 비동기 재지급/나중 훅 교체까지 <=1 피해를 보장하지 않는다. 알려진 선행 훅을 포함한 실제 게임 호환성은 QA 항목이다.

스윙 .16~.45초 사이에 앞쪽45도 이내·수평175 이하·높이차90 이하·지형 LOS의 가장 가까운 실제 포탑 한 기를 보조 인식한다. TESHitEvent와 같은 consumed 플래그를 공유해 정비/철거 중복 실행을 막는다. 숨은 프록시의 작은 충돌체에만 의존하던 문제를 보완한다. 벽/멀리/뒤쪽/빈 스윙/좌우 손/파워어택 및 Precision 동시 사용은 게임 QA가 필요하다.

## DoT / 상태이상
Character MagicTarget[4] AddTarget01을 실제 프록시 GetMagicTarget vptr로 확인한 뒤 체인을 보존한다. 소유 포탑만 대상으로 hostile/detrimental 지속 효과 및 비 Health 상태 효과를 거절한다. duration0의 순수 Health 및 Health+Health/Magicka/Stamina 즉시 피해는 허용한다. 둔화/마비/공포/빙결·스크립트 상태 등과 피해가 한 효과로 묶이면 해당 효과 전체가 거절될 수 있다. 이때 부수 Health 피해도 제거될 수 있다. 다른 DLL이 MagicTarget을 우회해 직접 상태/지속 피해를 쓰는 경로는 범위 밖이며 미검증이다. 일반 물리 피해나 모든 마법 피해에 대한 무적을 설정한 것은 아니다.

수명/퇴역/로드 때 소유 포인터 스냅샷에서 즉시 제거하며, secondary-base 오프셋을 Actor로 역산하지 않는다. 프로필·저장 파일을 수정하지 않는다. PROXY_MAGIC_GUARD/WRENCH_AV_GUARD vptr mismatch면 패치하지 않고 로그에 오류를 남긴다.

## 명중 / 사거리 / AI
몸통 spine/COM 노드로 조준하고 비행 중 박격포는 발밑 고정점을 사용하지 않는다. 목표 기준점의 속도를 샘플해 실제 PROJ 속도 또는 곡사 비행시간으로 최대2.5초 예측한다. 순간이동/2500초과 속도/긴 프레임/대상 변경이면 샘플을 초기화한다. 유도탄이나 강제 명중 피해는 추가하지 않는다. 회전·고도·곡사 안전 한계는 유지한다. 예측 시간은 C++ 실제 이동 목표 교차 수학검사에 포함했다. 실제 드래곤 명중률은 미측정이다.

도발은 사격 cone 밖 및 피해사거리 밖도 독립 탐색하도록 변경했다. .4초 후 currentCombatTarget 확인 로그를 추가했고 적별2초 재요청 제한을 둔다. 강제 AI/드래곤/다른 AI 모드와의 전환 보장은 없다. 세부 값과 원/실제 발사 차이는 BALANCE_REVIEW_KO.md 참조.

## 확인 질문 3개
1. 새 프로세스에서 방사·장거리·박격포의 모델, 날아가는 투사체/이동 광원, 충전·착탄 효과와 실제 피해가 모두 확인되는가?
2. 스패너 평타1회 정비/<=1 피해·강타1기 철거가 안정적이며, 동시 적 공격과 직접 고정 피해 모드가 예상대로 구분되는가?
3. 둔화/빙결/DoT가 차단되고 일반 직격 피해는 유지되며, 방사 반경 안 적의 실제 공격 목표 전환·철거 후 AI가 정상인가?
