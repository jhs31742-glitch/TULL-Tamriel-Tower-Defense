# 드웨머 실모델 제작 상태

현재 소유 원본은 DW_Rapid.blend, DW_Heavy.blend, DW_LongRange.blend, DW_Howitzer.blend다. 승인된 R6 기본형의 하부·포가·구동부를 기준으로 파생형 3종을 만들었으며 CP006에서 실제 NIF를 검토한다. 장거리형에는 C 시안의 다각형/테이퍼 포신·문양 패널·수정 아치를 반영했고, 중앙 판의 매립 수정·룬을 네 종류에 공통 적용했다. SF는 보류한다.

현재 재출력은 `variant_pipeline.py <Rapid|Heavy|LongRange|Howitzer> --source`를 사용한다. 편집된 .blend를 보존하며 공통 장식을 중복 추가하지 않고 출력·접촉 음영·형상·가동 검사·실제 NIF 렌더를 수행한다. 각 단계 실패 시 다음 단계로 가지 않는다. build_variant.py는 초기 무장 시드 제작용이므로 최신 장거리형 등에 다시 실행하면 시안 반영 수정을 덮어쓴다.

## 기본형 재출력
1. Blender background에서 export_rapid.py 실행. 검토된 .blend를 바꾸지 않고 SSE NIF를 재출력한다.
2. assets/Data/meshes/TTTD/DW_Rapid.nif를 Towers/TTTD_Rapid.nif로 복사한다.
3. Blender에서 bake_rapid_ao.py 실행. 실제 NIF에 접촉 음영 정점 색상을 저장한다.
4. Python 3.13에서 verify_dwemer.py Rapid 실행.
5. Blender에서 check_rapid_nif_motion.py 실행. 내보낸 최종 NIF의 606개 자세를 검사한다.
6. Blender에서 render_dwemer.py -- Rapid --poses 실행. 전면/측면/후면/45도/85도/하부 근접 렌더를 만든다.

내보내기/접촉 음영은 실제 3D 자산 처리다. 생성형 이미지로 게임 결과를 대체하지 않는다. 게임 구동과 렌더/성능은 별도로 검증한다.

## 제작 이력
build_dwemer.py는 최초 가족형 시드 생성기다. 최신 기본형을 덮어쓰지 않도록 --rebuild-family를 요구한다.
repair_rapid_articulation.py → polish_rapid.py → rebuild_rapid_base.py → fix_rapid_plate_parent.py → connect_rapid_drive.py → clear_rapid_drive.py는 체크포인트별 제작/수정 이력이다. 일부는 누적 편집이므로 최신 .blend에 무작정 반복 실행하지 않는다.
최신 가족형 재출력은 위의 --source 파이프라인을 사용한다. refine_longrange.py는 C 시안 수정 이력이며 지정된 R1 체크포인트에서 시작한다.
