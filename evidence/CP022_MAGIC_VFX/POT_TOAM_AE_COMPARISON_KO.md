# POT / TOAM / AE VFX 경로 대조

2026-11-21. 다른 모드의 소스·설치본·설정은 변경하지 않았다. 아래는 현재 로컬 소스와 보존된 네이티브 감사 자료를 읽은 결과이다. 오래된 문서의 성공 문구를 실제 게임 화면의 표시 성공으로 간주하지 않았다.

## 1. TOAM: 요청과 실제 모델 준비의 분리

참조: `G:/SkyrimDev/BasicAttackMagic/src/VFX/EngineCircle.cpp`, `EngineArtRequest.h`, `TransientVFXManager.cpp`, `VFXInstance.cpp`, `docs/CP026_POSTQA_STANCE_VFX_REPORT.md`.

- EngineCircle은 `BSModelDB::Demand`로 자원을 확인한 뒤 ARTO 요청을 제출한다. ProcessLists에서 정확한 대상/ARTO 조합의 ModelReferenceEffect를 별도로 획득하고, Get3D와 유효한 포즈가 준비된 뒤 표시 시간을 계산한다. 제출 로그는 화면 성공이 아니다.
- 취소된 비동기 요청이 뒤늦게 도착하면 표시하지 않는 유한 격리/정리 경로가 있다. FlashCloud에는 alpha가 처음 0인 컨트롤러를 인스턴스 시간으로 갱신하는 별도 처리가 있다.
- 현재 TTTD는 게임 엔진의 Projectile 소유자를 사용한다. 이 경로에 ARTO/직접 AttachChild/별도 피해 경로를 중복 추가하면 다른 수명 소유자나 중복 효과가 생긴다. 따라서 무조건 이식하지 않았다.
- TTTD 적용: 사격 전 전용 4개 NIF의 엔진 자원 요청 및 보유, 반환 오류/루트 로그 추가. 냉기 충전은 네이티브 제출 반환값을 효과 포인터로 사용하지 않는 어댑터로 통일하고, 최대 8개의 유한 관찰 항목에서 실제 효과 획득·3D 준비·부착·반경·1.5초 실패를 구분한다. 게임의 .3초 충전 효과 수명과 사격 판정은 임의로 늘리지 않았다.

## 2. POT: 원격 캐스터와 플레이어 효과 위치의 분리

참조: `G:/SkyrimDev/PathOfTULLBUNG/src/Inquisitor.cpp`의 GetSmiteVFXCaster/DispatchSmiteVFX, `Mage.cpp`의 kInstant CastSpellImmediate.

- Smite VFX는 FXEmptyActivator를 목표 위의 원격 원점에 두고 그 참조의 비액터 캐스터로 시전한다. 플레이어는 별도의 귀속 인자로 전달한다. 효과 원점과 피해 귀속을 같은 것으로 가정하지 않는다.
- TTTD 방사는 기존 포탑 프록시를 shooter로 유지한다. 장거리/박격포는 명시된 포구 origin과 useOrigin을 유지하고 직접 생성 마법의 castingSource를 kOther(보이스) 기본값에서 kInstant로 지정했다. 이 변경이 미표시의 단일 원인이라는 증거는 아직 없다.
- POT의 CastSpellImmediate 전체를 TTTD Launch로 대체하지 않았다. 박격포 속도/곡사 계산과 기존 아군 피해 방지를 그대로 유지해야 하기 때문이다.

## 3. AE 사례와 적용 한계

참조: `G:/SkyrimDev/BasicAttackMagic/docs/SE_AE_105_COMPATIBILITY.md`, `evidence/STAGE_EVIDENCE/TOAM_105_SE_AE_20261118/001_NATIVE_AUDIT.json`, `src/VFX/CircleTint.cpp`, 로컬 alandtse NG SDK.

- 네이티브 감사에는 SE/AE의 ApplyArtObject ID 22289/22769, ModelReferenceEffect 3D 위치 C8 및 부착 루트 별칭/소유권 점검이 포함된다. 현재 EngineArtRequest는 함수의 우연한 EAX/AL을 성공이나 포인터로 해석하지 않는다.
- TTTD 냉기 충전 어댑터는 이 두 ID를 사용하고 반환값을 버린다. 실제 효과는 ProcessLists와 가상 Get3D로 관찰한다.
- Projectile은 ModelReferenceEffect와 다른 클래스이다. C8 오프셋을 투사체에 복사하지 않았다. Projectile 상태는 기존 `GetProjectileRuntimeData()` 버전 접근자를 사용한다. AE 1.6.629 이상에서 달라지는 런타임 데이터 시작 위치를 직접 하드코딩하지 않는다.
- 확인한 AE 감사는 정적/빌드 근거이며 문서에도 AE 게임 VFX 미검증으로 명시되어 있다. AE에서 이 현상이 이미 완전히 해결되었다는 런타임 성공 사례는 이번 대조 자료에서 확인하지 못했다.
- TTTD의 SE 1.5.97 / AE 1.6.1170 허용 정책은 이전 후보와 동일하다. 새 AE 일괄 차단이나 다른 AE 지원 확대는 없다.

## 4. 자산 복구와 다음 관측

- 원본 바닐라 입자/애니메이션/컨트롤러 블록은 바이트 보존하고 길이가 있는 DDS 경로와 블록 길이만 다시 기록했다. 박격포 꼬리 두 형상의 숨김 비트만 예외다. 부착 후 공유 셰이더를 덮어쓰는 보정은 추가하지 않았다.
- 원본 참조 16종 텍스처를 전용 경로로 갖추었다. 기존 전용 자산의 셰이더 교체/모양 변경 이력 때문에 이 추가 4종이 종전 미표시의 직접 원인이라고 단정하지 않는다.
- `MAGIC_MODEL_PREFLIGHT`: 엔진이 실제 자원을 읽는가?
- `PROJECTILE_MODEL`: 모델이 없을 때 큐/생존시간/이동거리/캐스팅 소스/플래그가 어떤 상태인가?
- `FROST_CHARGE_ACQUIRED`, `FROST_CHARGE_MODEL_READY` 또는 `FROST_CHARGE_TIMEOUT`: 요청은 접수됐지만 짧은 효과가 준비 전에 끝나는가?

이 자료와 빌드 성공은 가시성 해결 판정이 아니다. 사용자 게임 QA 전까지 VFXVisibility=UNVERIFIED이다.
