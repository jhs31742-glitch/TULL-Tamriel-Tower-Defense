# 외형팩 교체 규격 / 0.3.0

## 구성
- 기능 본체: TULL Tamriel Tower Defense.esp, TTTDNative.dll, PEX, 사격음, 설치 주문/피해/수명/경험치/최대3기 규칙.
- 기본 외형: 승인된 드웨머 A 공통 하부와 Rapid/Heavy/LongRange/Howitzer 모듈.
- 선택 외형팩: 같은 4개 모델 경로를 덮는 메시와 그 메시가 참조하는 전용 DDS만 포함한다. ESP/DLL/PEX를 포함하지 않는다. SF와 드웨머 성능은 같아야 한다.
- MO2에서 외형팩을 기능 본체보다 높은 파일 우선순위에 놓는다. 두 외형팩을 함께 켜면 각 모델 경로의 최종 승자가 적용되므로 한 세트만 선택하는 구성을 권장한다. 새 버전 기능 본체는 계속 기존 DEV 폴더에 갱신한다.

## 모델 경로
- meshes/TTTD/Towers/TTTD_Rapid.nif
- meshes/TTTD/Towers/TTTD_Heavy.nif
- meshes/TTTD/Towers/TTTD_LongRange.nif
- meshes/TTTD/Towers/TTTD_Howitzer.nif

HF2 호환을 위해 meshes/TTTD/TTTD_HoverTurret.nif를 Rapid와 동일한 별칭으로 함께 둘 수 있다. 고유 무장은 4개이며 이 별칭은 다섯 번째 무장이 아니다. 현 HF2의 기본형 주문과 향후 0.3.0의 4종 주문이 같은 외형팩을 사용할 수 있게 한다. 파생형 자산만 설치했다고 현 HF2에 4종 주문이 생기지는 않는다.

각 외형팩의 텍스처는 전용 이름을 사용한다. 기본 드웨머는 textures/TTTD/DW_Atlas_*.dds. SF팩은 향후 SF_Atlas_*.dds로 분리해 불완전 혼합을 피한다.

## 공통 노드/좌표
- HTRoot(BSFadeNode), HTHoverBase, HTYaw, HTPitch, HTRecoil, HTBarrelSpin.
- 계층: HTRoot→HTYaw→HTPitch→HTRecoil→HTBarrelSpin→HTMuzzle1/2/3→HTFlash1/2/3.
- yaw는 Z축, pitch는 X축, bore forward는 +Y, up은 +Z. recoil은 로컬 -Y, 회전식 총열은 로컬 Y로 회전.
- 기본형은 3개 실제 총구. 단포신형은 3개 마커를 같은 단일 총구 위치에 둔다. 섞어 설치해도 같은 DLL이 총구 월드좌표를 사용한다.
- Node 이름은 파일 내 유일해야 한다. 조준관절 위치를 바꾸면 그 관절 아래 파츠와 총구도 함께 이동해야 한다. 분리된 파츠를 따라가는 별도 숨은 마커로 처리하지 않는다.
- NIF user12/stream100, DDS BC3(DXT5) full mip. Glow_Map을 쓰는 BSLightingShaderProperty는 GlowShader(2) 및 Diffuse/Normal/Glow 슬롯을 실제 파일에 기록해야 한다. 반사·마법 발광은 파츠의 생성 재질로 처리한다. ESP 레코드의 FormVersion44는 NIF 버전과 별도다.
- 바닥의 로컬 Z0은 설치 충돌 좌표다. 하부 부유 간격은 메시 내부에 둔다. 현 배율0.75, 최대 간격180 규칙을 기준으로 공통 하부 범위를 보존한다.

## 검증
- 모든 필수 노드/부모/유일성, 유한 정점·정상 삼각형, 바깥쪽 폐곡면, half UV 양자화 후 영면적 방지, texture VFS 경로를 검증한다.
- Rapid/Heavy/LongRange/Howitzer를 각각 설치해 조준·총구·반동·발광·수명·원형표시·처치 책임이 유지되는지 실제 게임에서 확인한다.
- SF R1 시안은 검토용이다. SF 메시 4종이 이미 완성되었다고 간주하지 않는다. 보관된 이전 SF 모델은 단일 기본형이며 새 규격의 4종 외형팩과 다르다.


## CP032 기본 색감 확정 / 2026-11-27
사용자 승인으로 D 갈색 청동을 기본 diffuse로 적용한다. 포탑 4종과 스패너의 공용 textures/TTTD/DW_Atlas_d.dds만 교체한다. A 기존/ B 새 청동은 OPTIONS/TextureSets/01_Original 및 02_Researcher_Bronze의 Data 구조로 원본 보존한다. 노멀·발광·기하·게임플레이는 동일하다.
