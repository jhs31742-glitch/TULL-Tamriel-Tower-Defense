# CP055 F-G 알파 생성 수정 / 0.6.21-cp055

## 실패 근거
CP054 실행 로그에서 FG_SURFACE_REJECT reason=alpha_clone12회, FG_SURFACE_READY0회였다. 준비 단계에서 중단되어 실제 F-G 배치에 도달하지 못했다. 보관 로그는 CP054_FAILED_RUNTIME.log와 RUNTIME_FAILURE.json이다.

## 확인 및 수정
- 보관된 SE1.5.97 실행 코드의 NiAlphaProperty::CreateClone(RVA C679B0)에서 컨트롤러가 없고 관련 플래그 조건을 만족하면 원본 포인터를 반환하는 분기를 확인했다(SE_ALPHA_CLONE_CODE.txt). 따라서 일반 Clone()이 항상 새 알파 객체를 준다는 이전 가정이 잘못됐다.
- SDK가 제공하는 NiObject::CreateDeepCopy(NiPointer<NiObject>&)로 독립 복사한다. CommonLibSSE-NG src/RE/N/NiObject.cpp의 SE68839/AE70191 전달 함수를 사용한다. 생성자/힙/vtable을 직접 조립하거나 엔진 전역 복제 플래그를 수정하지 않는다.
- 효과별 불꽃용/연무용 알파 속성을2개 만든 뒤 수정 없이 각 그룹에서 공유한다. 원본과 서로 다른 객체인지, 서로 독립인지, 타입이 NiAlphaProperty인지 확인한다. 원본 플래그/threshold 보존도 검사한다.
- 불꽃 SRC_ALPHA→ONE, 연무 SRC_ALPHA→INV_SRC_ALPHA는 기존 F-G와 같다. 색/형상/조각 수40+8/수명/확산/애니메이션/텍스처/메시/피해 범위를 바꾸지 않는다.
- 기존 모호한 alpha_clone 대신 deep-copy의 null/shared/type/extra-state/original-mutated 단계를 구분한다.
- FG_ALPHA_READY(알파 생성), FG_SURFACE_READY(48개 분기 준비), FG_INSTANCE_COMMITTED(부모 연결/배치), FG_DRAW_STATE(0.15초 이후 양수 투명도 조각 수)를 구분한다. 어느 것도 실제 픽셀 또는 사용자 시각 승인으로 취급하지 않는다.

## 검사 및 보존
- DEV/PUBLIC Release 빌드, CTest각5/5. 이 검사는 엔진 안에서 CreateDeepCopy를 실행한 결과가 아니다.
- 진단 로그를 제외한 F-G pose 코드와 재질 설정문 동일. flame_visual_math.hpp/검사 코드/메시/DDS와 이전 렌더는 그대로다. 외형 변경이 없어 새 렌더를 완료했다고 주장하지 않는다.
- Native 변경은 알파 생성/진단2파일 및 버전 표시3파일이다. 그 외 Native 소스와 충전/홀로그램/곡사포/설정/전투 코드를 보존한다.
- 설치 파일 전체와 비대상 파일, 사용자INI/ESP/프로필 해시, DEV/PUBLIC ZIP 재개봉/내용 해시를 검사한다.
- 게임 실행/조작/종료 없음. 실제 엔진에서 독립 알파 생성·48개 배치·F-G 출력 성공은 새 게임 로그와 사용자 화면 확인 전이다. CP054 실패 기록을 성공으로 바꾸지 않는다.

## 게임 확인 질문
1. FG_ALPHA_READY와 FG_SURFACE_READY가 기록되는가?
2. FG_INSTANCE_COMMITTED 및 FG_DRAW_STATE의 nonzeroOpacity가 양수로 나오는가?
3. 화면의 F-G 화염과 충전/홀로그램/설정이 정상인가?
