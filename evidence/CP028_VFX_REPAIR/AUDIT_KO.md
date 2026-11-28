# CP028 — 22:03~22:07 사용자 시험 후 VFX·탄 이동·아군 접촉 수정

## 시험 판정
- CP026 설치 DLL SHA256 `144a016bc0074d1fbac97e606c2fcaa399a500894d9137038a84555b86bbe13d` 확인.
- 이번 CTD/프리징 없음: USER_OBSERVED_NO_REPRO. 이전 Z 프리징을 해결 확정으로 변경하지 않는다.
- 공격 효과: FAIL_USER_RUNTIME. 정비 외형: FAIL_USER_RUNTIME.
- 사용자 스크린샷과 `TTTDNative_USER_2207.log` 보존. 로그의 SUBMITTED/ACQUIRED는 원하는 화면이 보였다는 증거가 아니다.

## 공격 효과 / NIF 직접 대조
실제 설치 TOAM_1.0.6_SE_AE_Main의 Beam_Body_Unit_Static.nif 및 POT 1.0.5의 TULL_Barrier_GlyphRise.nif를 houseCARL과 PyNifly로 읽었다. NIF 헤더, 루트, 각 shape의 셰이더/플래그/알파/텍스처/정점/삼각형/바운드/컨트롤러를 CP026 전후와 `VERIFY.json`에 기록했다.

- TOAM 빔: SSE 12/100, NiNode, BSEffectShaderProperty, SRC_ALPHA→ONE, 깊이 쓰기 없음.
- POT 장벽: SSE 12/100, BSFadeNode, BSEffectShaderProperty, SRC_ALPHA→ONE, 컨트롤러와 billboard 포함.
- 기존 TTTD: SSE 12/100, NiNode, BSLighting GlowShader, 일반 알파 합성. 이 차이만으로 NIF 전체가 잘못됐다고 단정할 수 없다. POT의 애니메이션/동작 그래프는 TTTD의 주 스레드 입자 수명 관리와 다르므로 복사하지 않았다.
- 수정: 승인된 8종의 정점/삼각형/UV는 동일하게 유지하고 실제 TOAM 효과 셰이더 구조로 재작성. 연기만 일반 알파, 발광 효과는 가산 알파. 모든 shape 바운드 반경 양수, 텍스처 존재 및 BC3 전체 mip 검사 통과.
- 로그는 8종 모두 Demand error=1(kNotExist), root=false이며 입자 0이다. 이는 엔진 리소스 조회 실패를 보여 주며, NIF 파싱 성공이 게임 표시 성공을 뜻하지 않는다.
- TOAM과 같은 `meshes\\` 포함 경로로 Demand, 상대 경로 대조 및 최대 3회 제한 재시도. OS 읽기/BSResource 읽기/Demand 결과를 분리 기록하고 기존 탄환·TOAM 빔을 로딩 대조군으로 기록한다. 기존 역분석상 접두사 정규화도 있으므로 접두사 하나가 근본 원인이라고 확정하지 않는다.
- 별도 표현이 로드되지 않으면 네이티브 탄 모델을 숨기지 않는다.

## 정비 표면 효과
CP026의 FillTexture는 RGB가 모두 255이고 알파 채널에만 흐름이 들어 있다. EFSH는 MembraneGrayscaleAlpha를 설정하여 RGB 회색조를 읽는다. 따라서 마스크와 설정이 불일치한다. 스크린샷의 균일한 분홍 착색과 부합하지만 실제 GPU 단계의 단일 원인 확정은 아니다.

수정: 기존 승인 흐름 알파를 RGB에도 기록하여 회색조 마스크로 사용한다. SRC_ALPHA→ONE 가산 합성으로 본체 질감 위에 발광을 더한다. TextureCountU/V의 0을 1로 수정한다. 별도 고리나 신규 외형으로 바꾸지 않는다. 정비 EFSH 적용/종료 방식은 유지하며 예전 프리징을 해소했다고 주장하지 않는다.

## 탄 이동 / 피해 / 아군 충돌
- CP026 장거리·곡사포: loaded3D=false, queued=true, life=0, moved=0이 1.5초 뒤에도 기록된다. 발사 핸들만으로 정상 이동·피해를 주장할 수 없다.
- 새 이름의 Transport는 기존 TTTD_Bullet와 바이트 동일하지만 로드되지 않았다. 모델 내용만으로 이 실패를 설명할 수 없다. 실제 Rapid에서 loaded=true인 기존 TTTD\\TTTD_Bullet.nif 경로를 장거리·곡사포 물리 탄에 복구했다. 승인된 냉기/메테오 표현은 별도 VFX가 담당한다.
- 폭발은 복제한 새 이름 대신 바닐라 `Magic\\FireBallExp01.nif` 경로 사용. 해당 경로에 다른 모드의 자산 대체가 있으면 그 승자가 적용될 수 있다.
- 피해 전 접촉 필터와 AddImpact 필터가 기존에는 Rapid 및 배치 탄만 대상으로 했다. 장거리·곡사포를 포함한 TTTD 사격 탄 전부에 동일한 아군/포탑 프록시 제외 적용. 타 모드 탄의 기존 호출 체인은 보존한다. 적/환경 접촉은 기존 엔진 처리로 전달한다.
- collector의 B가 발사체 자신인 경우 A에서 접촉 상대를 찾는다.
- 지형 LOS는 원래 actor 계층을 무시하며 포탑 ACTI는 SetCollision(false)이다. 지형/벽을 통과시키는 수정은 하지 않았다.
- 제한된 OWN_PROJECTILE_IMPACT와 0.5초 SHOT_OBSERVATION 기록 추가. HP 변화는 여러 공격이 섞일 수 있어 attribution=UNPROVEN으로 명시한다. 아직 실제 포탑 간 차단 또는 명중률 개선이 게임에서 입증된 것은 아니다.

## 검증 및 남은 확인
DEV/PUBLIC 빌드 성공, 각각 CTest 3/3. ESP는 47개 중 43개 동일, 4개 레코드의 6개 필드만 변경. SE/AE 허용 정책·경제·밸런스·스패너·프록시 면역 코드는 이전과 SHA 동일. 게임 실행, 프로필/로드 순서, 세이브 수정 없음.

다음 게임 화면과 새 로그가 필요하다. VFX_RESOURCE의 성공 여부와 별개로 실제 불꽃·탄환·충전·폭발을 눈으로 확인해야 한다. 정비 표면은 금속 본체가 유지되면서 붉은 흐름이 움직이는지 확인한다. 포탑을 겹쳐 둔 경우/떼어 둔 경우의 탄 이동·착탄·적 체력을 비교한다. 이 단계 전에는 RUNTIME_PASS 또는 정상화 완료로 판정하지 않는다.
