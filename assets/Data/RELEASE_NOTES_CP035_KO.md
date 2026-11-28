# CP035 TOAM 모델 경로 복구 / 0.6.6 후보

## 사용자 지시 및 실패 판정

2026-11-27 사용자는 CP034에서 공격 효과가 다시 제대로 표시되지 않는다고 보고하고, 기존 시행착오를 반복하지 말고 작동했던 TOAM 방식으로 구현하라고 지시했다. 이후 공격 효과 정상화를 최우선으로 계속하면서 정비 버프는 새 시안을 제시하고 승인 후 진행하도록 별도 지시했다. CP034 공격 VFX는 FAIL_USER_RUNTIME으로 기록한다. 정비 신규 시안은 승인 전 미설치다.

## 실제 실패 증거

13:36:51 실행 로그는 0.6.5-cp034 / SE1.5.97이다. 사용자 영상은 13-44-39.mp4, 280.61초, 1600×900이며 8초 간격 35프레임을 추출해 확인했다. 원본 로그는 USER_CP034_FAIL.log로 보존했다.

로그의 ART_REQUEST 203건과 ART_EFFECT 203건은 요청·객체 획득 증거다. 공격 모델의 FIRST_POSE는 없고, FIRST_POSE 8건은 모두 기존 CP031 Aura다. 새 공격 모델에는 MODEL_3D 단계의 ART_TIMEOUT 93건이 있다(Rapid19/Flame19/Ice12/WarmCharge38/Meteor5). 나머지 요청이 모두 성공했다는 뜻은 아니다. 일부는 취소·소유자 종료 등으로 timeout 전에 끝난다.

따라서 이번 관찰의 우선 실패 단계는 **모델 3D 준비**다. 위치/밝기/bounds/grace를 바꾸어 해결됐다고 주장할 근거가 없다.

## TOAM 원문 대조

읽은 실제 구현: BasicAttackMagic/src/VFX/EngineArtRequest.h, EngineCircle.cpp, src/Arcana/BeamPresentation.inl, CirclePresentation.inl 및 Plugin.cpp의 Request/MoveArt. 원문 시행착오: evidence/DEV_ASSETS/001_DEV_LESSONS.md의 CP019~CP021, CP021 author 실패/CloneShape 복구, R3/R4 return-contract 기록. 원본 TOAM 프로젝트는 수정하지 않았다.

- 실제 요청의 void 반환 계약을 유지한다. AL/EAX를 성공값으로 판단하지 않는다.
- 정확한 대상/전용 ARTO 획득과 3D/pose, 제한 시간/격리, 획득 뒤 수명 갱신을 구분한다.
- TOAM은 ESP에 기록된 모델을 읽고 BSModelDB::Demand로 실제 모델/pose 준비를 검사한다. CP034가 도입한 실행 중 SetModel 교체를 제거했다.
- CP034 새 모델은 새 NiNode 루트/숨김 그룹으로 작성됐다. 표시됐던 CP031/TOAM Beam 및 Aura는 BSFadeNode다. **이 차이는 확인된 구현 차이이며, 각각의 단독 인과가 게임에서 분리 검증된 것은 아니다.**
- TOAM의 실제 자산 제작 복구 기록은 CreateShapeFromData의 기본 셰이더 문제를 피하고 native nifly::CloneShape로 실제 셰이더/알파 자식을 복제했다. 이번 제작도 이 경로를 따른다.

## 수정

### 자산 제작

실제로 표시됐던 TOAM Arcana_Beam.nif(SHA256 47c3fbeb6592c2a787377d9457665863535b052b935ab703486269e1178f2068)를 native nifly로 불러온다. 그 BSFadeNode/헤더와 실제 geometry/shader/alpha clone을 기준으로 작성한다. New()/initialize()/CreateShapeFromData를 사용하지 않는다.

원본 shader/alpha 자식을 CloneShape로 복제한 뒤 승인 방향의 기하/UV/색/텍스처를 넣는다. 원본 빔 형상은 제거하므로 긴 빔으로 되돌리는 변경이 아니다. 실제 TOAM 원본 파일은 수정하지 않는다. 출력은 CP035 전용 Rapid/Ice/Meteor/Flame/Charge 5종이며 기하·UV·기본색·발광 배율은 CP034 시안과 전수 대조했다. native 저장/재읽기와 별도 PyNifly 읽기를 통과했다.

충전은 냉기/온기 그룹을 하나의 고정 모델에 담고 인스턴스에서 표시 그룹을 선택한다. 실행 중 ARTO 모델 경로를 바꾸지 않는다. 기존 30개 ARTO의 Model.File만 houseCARL in-place 편집하고 읽어 확인한다. 새 ARTO/FormID/마스터를 추가하지 않는다.

### 런타임

TOAM과 같이 모델 경로를 ESP에서 읽고, 고유 경로별 Demand/AS_CirclePose 검사를 한 번 수행한다. 실제 게임 리소스 스트림의 바이트 수/FNV64도 기록해 디스크 파일과 엔진이 읽은 파일을 구분한다. 준비되지 않은 모델로 요청을 계속 쌓지 않는다. 기존 native 탄환/피해는 표시 준비 여부와 독립이다. timeout을 늘리거나 새 전역 훅/프레임 폴링을 추가하지 않았다.

CP034의 비행 상태 보정·실제 접촉 대상 로그·밸런스·스패너 기능은 변경하지 않는다. 기존 정비 buff() 함수와 Aura 경로도 그대로 유지한다. 신규 정비안은 게임 적용 대상이 아니다.

## 검사 및 한계

DEV/PUBLIC 빌드와 각각 CTest3/3 통과. 두 빌드의 오류 로그를 별도 검사했다. 기하/UV/색 보존, BSFadeNode 루트, 실제 셰이더·알파, SetModel 제거와 TOAM 모델 준비 검사 도입을 확인했다. 기존 CP034의 평면 NiNode 제작본을 구조 회귀 검사에서 거부한다. 이 검사는 엔진 표시 성공의 증명이 아니다.

설치 전 전체 모드 파일/프로필 해시와 ESP 원본을 보존했다. ESP 변경은 30개 공격 ARTO 모델 경로로 제한하며 비대상 레코드 비교를 수행한다. 기존 D 색감/개인 INI/경제/SE·AE 허용 정책/다른 모드/정비 기존 자산을 보존한다. 실제 실행 결과는 RUNTIME_RESULT.json이 있으면 그 기록을 기준으로 한다. 없는 경우 새 게임 실행·인게임 표시 복구는 미검증이다.

## 정비 버프 병행 시안

별도 evidence/CP035_MAINTENANCE_REVIEW에 실제 포탑 모델로 A 황금빛 표면 통전 / B 청백색 유도 코일 / C 붉은 과충전 점화의 오프라인 36프레임 GIF를 제작했다. 지면 기점 대신 기체 측면 접점과 기계부를 기점으로 구성한다. Blender 동작/발광은 게임 구현이나 게임 밝기를 보장하지 않는다. 사용자 승인 요청을 제시했으며, 승인 전에는 새 정비 효과를 설치하지 않는다.

## 핵심 확인 질문 3개

1. 실제 엔진에서 다섯 고정 모델의 리소스 바이트·MODEL_PROBE root/pose와 공격 효과의 3D/화면 출력이 일치하는가?
2. 연사/냉기탄과 분사/메테오가 다시 표시되며 기존 긴 빔·포구 비행 꼬리 문제를 재도입하지 않았는가?
3. 정비 시안 A/B/C 중 어떤 방향이 승인되며 시작 위치·밝기·기체 발광 면적을 어떻게 조정할 것인가?
