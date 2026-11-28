# CP047 — 곡사포 입자 자체 탑재

2026-11-28 / CP046 위 자산·ESP 수정. DLL과 UI 버전은 0.6.14-cp046 그대로이며 재빌드하지 않았음.

## 적용
- 곡사포 Meteor의 BSValueNode 5/6/35를 전용 번호 1001/1002/1003으로 교체.
- TTTD ESP 자체 ADDN 000854/000855/000856 추가. MasterParticleSystem, cap=0, 기존과 같은 bounds. Sound 없음. 마스터는 Skyrim.esm만 유지.
- 전용 MPS NIF 3개와 DDS 4개를 TTTD/CP047 경로로 탑재. 공용 MPS/EmbersHD/effects 경로를 참조하지 않음.
- 이번 변경은 현재 우선 파일의 모습을 고정하는 작업임. Spark는 원본 게임, Smoke NIF는 CS Particle Patch, Fire NIF는 Embers XD, 연기 DDS는 Better Dragon Breath, 불꽃 DDS는 Embers XD에서 복사. 외부 모드 설치 여부와 이후 교체에 영향받지 않도록 연결까지 분리.
- 원본 파일과 출처 SHA는 evidence/CP047_PRIVATE_MORTAR/SOURCE_INVENTORY.json 및 ASSET_VERIFICATION.json에 기록. 로컬 개발용 후보이며 외부 재배포 허가를 확인한 결과가 아님.
- CP046의 곡사포 방향·추적 수정 보존. 이번에는 세 정수 인덱스와 네 텍스처 문자열만 수정. 입자 컨트롤러·방향·속도·수명·색상 변경 없음.

## 검증
기존 84개 레코드의 헤더·본문 동일. ADDN 3개만 추가. 기존 ESL 플래그와 마스터 동일. 세 인덱스는 조사한 활성 ADDN 200개와 중복 없음. 다른 모드 파일 변경 없음. 설치 시 기존 DLL/UI/설정/홀로그램 좌표/회복량/사거리 보존을 해시로 검증.
종속 그래프: Meteor → 전용 ADDN → 전용 MPS → 전용 DDS. 각 MPS 내부 추가 ADDN/NIF/외부 재질 참조 없음. NIF 4개 독립 파서 로딩 확인.
환경의 무관한 Haze_Arsenal_Marksmanship.esp 및 The Modern Scrolls - Textures.bsa 읽기 실패 때문에 전체 환경에 대한 완전 무결성 판정은 하지 않음.

## 미확인
게임 미실행. 곡사포 후방 꼬리·전용 ADDN 실제 엔진 재생·명중 결과는 사용자 게임 확인 필요. 충전·홀로그램·화염 시각 복구를 이번 작업으로 확인한 것이 아님.
SKSE/Address Library/PrismaUI/Skyrim 본체 등 의도된 기본 실행 의존성은 유지. 다른 모드가 TTTD 전용 경로 또는 동일 새 ADDN 번호를 직접 덮으면 영향 가능. 이번 조치는 공용 ADDN 5/6/35 및 그 공용 자산 교체에 대한 의존을 제거함.
