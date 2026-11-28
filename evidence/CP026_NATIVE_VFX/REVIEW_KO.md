# CP026 공격·정비 효과 검토 후보

## 상태와 승인 경계

실제 신규 NIF 6개와 전용 DDS를 ART_CANDIDATE에 작성하고 다시 읽어 Blender로 렌더했다. PREVIEWS/REVIEW_SHEET.png는 실제 메시의 오프라인 렌더이며 Skyrim 화면이 아니다. MAINTENANCE_FLOW.gif는 제안하는 상승·회전 동작의 오프라인 예시다. NIF 자체에 이 동작이 완성되어 있다는 의미가 아니다. 인게임 표시 및 AE 실행은 미검증이며 사용자 승인 전 설치·게임 연결을 진행하지 않았다.

설치본 CP025 목록 93개 파일과 해시를 대조했다. 92개는 동일하다. SKSE/Plugins/TTTDSettings.ini만 CP025 기록과 다르며 이번 작업에서 해당 파일을 쓰지 않았다. 현재 설정을 보존한다. 설치본 DLL/ESP/기존 자산 변경 없음.

## 별도 확인: CP025 사용자 시험

- 전설화·퍽 초기화: 사용자 확인에 따라 PASS_USER_RUNTIME.
- 스패너 타격 개선: 사용자 확인에 따라 PASS_USER_RUNTIME. 캡처한 로그에 WRENCH_FIXED_DAMAGE applied=1이 13회 존재한다. 다른 모든 DLL 조합의 무결성을 의미하지 않는다.
- 재화·스펙 적용과 방사형 범위 도발: USER_OBSERVED. TAUNT_RESULT에서 실제 표적 일치 67회, 불일치 31회로 모든 상황의 도발 성공을 판정하지 않는다.
- 마법 효과 및 연사탄 가시성: FAIL_USER_RUNTIME 유지. 자산 작성·정적 검사로 실패 판정을 통과로 바꾸지 않는다.

## 별도 확인: 공격 표시 실패 근거

17:26:12 MAGIC_MODEL_PREFLIGHT에서 FlameSpray/IceLance/MortarOrb/FrostCharge는 error=1 root=false, 같은 호출의 TTTD_Bullet은 error=0 root=true다. 마법 투사체는 loaded=false, queued=true, life=0, moved=0으로 기록된다. 단순 발광 누락만으로 설명되지 않는다. 파일 경로·그래프·의존성·엔진 초기화 경로를 분리 검증해야 하며 단일 근본 원인을 확정하지 않는다.

연사탄은 loaded=true/culled=false지만 사용자에게 보이지 않는다. 속도 25,000, 사거리 700이면 이동 시간은 약 28ms다. 기존 작은 탄체와 짧은 노출은 가시성 저하의 후보이며 확정 원인은 아니다. 새 탄체는 더 긴 황금색 발광 중심을 갖는다. 승인 후 피해 판정 속도와 별도로 짧은 시각 잔상을 유지하는 방식을 연결할 계획이다. 현재 연결은 미구현이다.

TOAM의 Source는 BasicAttackMagic/src/Arcana/ArsenalFeatures.inl 및 BeamPresentation.inl을 대조했다. native Projectile::Launch와 별도 ShowBeam 표현, 소유자·수명 정리 구조를 참고한다. VFX/VFXInstance.cpp의 Demand→Clone→AttachChild→Update 및 경계 갱신도 확인했다. 로드/부착 로그가 실제 화면 출력을 보장하지 않는다는 구분을 유지한다.

드래곤 상대 마법 공격은 이 로그상 초기화·이동 정체부터 해결해야 한다. 비행 표적 조준·예측·고도·실제 명중률은 그다음 분리 확인 대상이며 사거리만의 문제로 단정하지 않는다.

## 별도 확인: 정비 버프 시안

POT 보관본 TULL_Barrier_GlyphRise.nif와 TDS CP008 보관본 aura_00.nif를 실제로 읽었다. 두 파일 모두 GlyphColumn 계열 12개 형상을 가진다. 이 보관 자산의 구조와 상승 표현 방향을 참고했으며 현행 게임 표시 성공의 증거로 취급하지 않는다. 신규 TTTD 버프는 붉은 분절 띠와 위로 흐르는 가는 빛으로 새로 작성했다. 다른 모드 원본은 수정하지 않았다. 포탑에 부착하고 버프 시작/종료·삭제/로드 시 정리하는 실행 코드는 승인 후 연결 대상이다.

## 별도 확인: 폭발 원본

현재 TTTD EXPL 820은 여전히 Magic/FireBallExp01.nif를 참조한다. MGEF 810이 EXPL을 소유하고 PROJ 80D의 Explosion은 null이다. 실제 VFS 승자는 Flame VFX Edit이며 다음으로 Embers XD/Particle Patch/바닐라 BSA가 존재한다. 현재 경로가 바닐라 이름이라는 사실과 공급 바이트가 바닐라라는 사실은 다르다.

Skyrim - Meshes1.bsa에서 원본 28,912바이트 FireBallExp01.nif를 VANILLA_EXPLOSION에 추출했다. 승인 후 TTTD 전용 위치에 원본 NIF를 byte-identical로 배치하는 후보로 사용한다. 원본 텍스처 참조는 유지되므로 텍스처의 기존 VFS 덮어쓰기는 별도 고려 사항이다. 다른 모드 파일이나 전역 바닐라 경로를 덮지 않는다. 폭발 피해/반경 등 밸런스 값은 시각 복원을 이유로 바꾸지 않는다. 투사체가 이동·착탄하지 않는 문제도 폭발 누락에 기여할 수 있다.

## 확정된 후속 변경

장거리형은 강화 완료 최대 2,000으로 승인되었다. +10/+20/+30% 구조를 유지하고 기본값을 2000/1.3으로 계산하는 변경을 후속 통합에 포함한다. 현재 소스·설치본 사거리 값은 이 검토 단계에서 변경하지 않았다. 시안 승인 후 연결·빌드·배포 검증을 수행하며 실제 화면 가시성은 별도 사용자 시험으로 판정한다.

## 검토 질문

1. 연사탄·냉기탄의 밝은 중심과 꼬리 길이가 적절한가?
2. 화염방사 줄기와 곡사탄의 부피·색상이 적절한가?
3. 붉은 정비 효과의 강도와 상승 흐름이 적절한가?
