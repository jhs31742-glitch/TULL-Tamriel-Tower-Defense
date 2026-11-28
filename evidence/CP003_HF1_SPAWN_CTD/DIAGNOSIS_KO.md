# 설치 즉시 CTD / 0.2.0 HF1 수정 근거

## 확인한 증거
- 사용자: 설치 능력 사용 직후 즉시 종료.
- 동일 사고 CrashLogger: Skyrim SE 1.5.97, d3d11.dll+0104424 읽기 접근 위반. RSP+140의 BSTriShape 이름은 HTFlashGeometry2, 소유 모델 TTTD/TTTD_HoverTurret.nif, TULL Tamriel Tower Defense.esp의 터렛 Activator.
- SkyrimDiag: 터렛 NIF 로드 기록이 충돌 약 109ms 전. CommunityShaders는 렌더 콜스택에 있으나 이것만으로 그 DLL의 자체 결함을 확정할 수 없다.
- Papyrus: 04:21:23 DEPLOYED slot=0. TTTDNative.log는 DLL 0.2.0 SE 로드 및 DATA_LOADED까지 있고 ATTACH/TARGET/FIRST_SHOT이 없다. 이번 재현은 발사 전 새 메시의 첫 렌더 경로에 가장 부합한다. 정확한 단일 필드의 인과는 수정 전후 게임 비교 전 미확정이다.
- PrismaUI: 04:20:34 TTTD/index.html 로드 완료. UI의 문서 로드는 확인되지만 월드 위치 표시는 미검증이다.

## 생성 코드의 확정 결함
1. PyNifly NiShape.set_texture(slot: str, texturepath)는 Diffuse/Normal/Glow 이름을 받는다. 숫자 0/2를 넘긴 기존 코드는 실제 파일에 비어 있는 텍스처 슬롯을 남겼다. 발광 3개 및 탄환 1개에 공통이다.
2. Glow_Map을 켰지만 Shader_Type은 Default(0)였다. 원래 몸체의 발광 재질과 달리 GlowShader(2) 종류를 지정하지 않았다.
3. 8개 삼각형 전체의 UV가 (0.5,0.5) 한 점이었다. 조명 셰이더용 접선 기저를 정의할 수 없는 영면적 UV이며 모든 정점 노멀도 고정 (0,0,1)이었다.
4. 이전 의존성 검사는 빈 경로를 건너뛰어 누락을 검출하지 못했다. 이번에는 생성형 형상의 필수 슬롯 존재와 셰이더 종류, UV 면적까지 검사한다.

참고: 로컬 SDK의 BSLightingShaderMaterialBase 크기는 0xA0이고 Glowmap 파생형은 0xA8이며 추가 glowTexture가 있다. 공개 엔진 재구현의 Glowmap 경로 역시 파생형으로 캐스팅해 그 텍스처를 읽는다. 따라서 종류/플래그 불일치가 잘못된 재질 데이터를 읽게 할 수 있다는 해석은 타당하나, 덤프에서 그 필드 자체를 확정한 것은 아니다.
참조: https://github.com/Nukem9/skyrimse-test/blob/master/skyrim64_test/src/patches/TES/BSShader/Shaders/BSLightingShader.cpp#L322

## 수정 및 검증
- 총구 3개와 탄환의 필수 텍스처를 이름 기반 API로 연결하고 GlowShader(2)로 지정했다. 독립 면 노멀 및 영면적이 아닌 UV로 재작성했다.
- 기존 몸체 23개 shape의 정점/삼각형과 기계적 부모 노드는 보존했다. DLL·PEX·ESP는 수정하지 않았다.
- 기존 불량 파일이 회귀 검사에서 거부되고, 수정 파일의 필수 슬롯/종류/UV/노멀 검사가 통과한다. NIF 재읽기 및 texture 경로·DDS 검사를 통과한다.
- 사용자 추가 요청에 따라 몸체 노말맵은 256→1024, 11 mips BC3로 보강했다. 재질 8종의 가공선·흠집·미세 패임·반사 마스크를 수치 생성했다. 실제 geometry silhouette는 바꾸지 않는다. SURFACE의 전후 이미지는 Blender 오프라인 미리보기이며 인게임 결과가 아니다.
- Community Shaders·전역 그래픽 설정은 변경하지 않았다. 높은 커밋 사용량은 별도 상황 증거이나 이번에는 구체적인 TTTD 자산 결함을 우선 수정했다.
- HF1의 게임 재시험은 대기 상태다. 설치 직후 표시, 첫 발사, 반복 설치/소멸을 차례로 확인한다.
