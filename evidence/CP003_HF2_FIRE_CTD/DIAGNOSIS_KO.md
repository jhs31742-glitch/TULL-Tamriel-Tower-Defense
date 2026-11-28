# HF2 공격 직전 CTD 수정 / 2026-11-19

## 사고 및 직접 근거
- 원본: crash-2026-11-19-04-06-23.log, SkyrimDiag 20261119_130617_338. SE 1.5.97.
- HF1 메시로 3기가 ATTACH되고, 13:06:16 세 터렛이 적 FF003197을 획득한 뒤 FIRST_SHOT 없이 종료했다. 이번 로그는 이전 총구 렌더 CTD와 다르다.
- 크래시: SkyrimSE.exe+6330C4, ID37832+34, RDI=0x17을 포인터로 사용해 주소0x1F 읽기 실패.
- 호출자 TTTDNative.dll+224D8은 구 DLL tick의 숙련도 읽기 직후다. 구 바이너리 +224CA~224D5는 player 주 vtable을 읽고 EDX=0x17(Enchanting), RCX=player로 vtable+8을 호출했다. ActorValueOwner 하위 객체 조정이 없다. 뒤의 두 번째 호출도 0xA(Smithing)를 같은 잘못된 수신자에 전달한다.

## 수정
- AsActorValueOwner()의 런타임 접근자를 경유해 현재 Smithing/Enchanting 값을 읽는다. null/비유한 값은 발사 거부로 처리한다.
- 새 DLL의 +22A73~22A8F에는 런타임 구분 후 0x16 또는 0x17에 8을 곱하여 player+0xB0 또는 player+0xB8 하위 객체로 옮기는 코드가 있다. 해당 수신자에서 AV 가상 함수를 호출한다. NEW_DISASM.txt 보존.
- 발사 전 FIRE_BEGIN 로그에 실제 두 숙련도/배율/총구 위치를 남긴다. 기존 GetAVEffect→Projectile 및 EFIT 크기 계약도 로드 시 확인한다.
- 오디오 SetPosition(NiPoint3)도 기존 TOAM 연구록에 기록된 Win64 ABI 오류 경로여서 제거했다. 같은 위치의 실제 함수는 handle*, float X, float Y, float Z이며 SE66370/AE67631을 선택하는 어댑터로 호출한다. 이것은 이번 덤프의 직접 크래시 원인이라는 주장은 하지 않는다.

## 기존 모드 연구와 대조한 파일
1. BasicAttackMagic/docs/TOAM_RESEARCH_COMPENDIUM.md §4: 다중 상속 인터페이스 조정, ApplyArtObject BOOL/포인터 ABI 오류, aimed carrier의 GetAVEffect 메타데이터 누락 CTD, 오디오 scalarXYZ ABI 시행착오.
2. BasicAttackMagic/src/Core/MagickaTransaction.cpp: AsActorValueOwner 사용을 현재 실제 소스에서 확인.
3. BasicAttackMagic/src/Audio/SpellAudio.cpp: SetPositionScalars 어댑터 및 정확한 SE/AE 허용 목록.
4. BasicAttackMagic/evidence/STAGE_EVIDENCE/S03_VFX_RUNTIME_FOUNDATION/S03-013_R11_AUDIO_PRODUCTION_20261019/NATIVE_AUDIO_UNPACKED_AUDIT.json: SE66370/RVABED920 실제 함수가 X/Y/Z를 XMM1/2/3로 받는 역어셈블리.
5. BasicAttackMagic/src/Arcana/ArsenalFeatures.inl: player shooter + LaunchData + power 배율의 기존 발사 구조.
위 프로젝트는 읽기 전용으로 참고했으며 수정하지 않았다. 과거 게임 검증과 이번 TTTD 검증은 구분한다.

## 병행 사용자 요청
- 후방 하우징/방열구/호스/지지대 등 이름 있는 30개 장식 오브젝트를 정확히 매칭해 9504개 삼각형만 제거했다. 잔존 삼각형의 위치/노멀/UV 및 기계 노드를 검증했다.
- Rapid/Heavy/LongRange/Howitzer 프로필을 분리했다. 기본 Rapid만 실제 게임에서 활성이다. 다른 유형의 무장과 곡사 탄도는 아직 미구현이다.
- SF 아트 아카이빙 완료. 드웨머 마도공학 컨셉은 승인용 시안만 작성하며 승인 전에 게임 자산에 적용하지 않는다.

## 확인 범위
- Release 빌드, 4200 SDK 행렬 사례, 실제 어댑터의 수신자 경유/빈 입력/NaN 방어 및 scalar 오디오 인자 전달 테스트 통과.
- 구 코드의 잘못된 직접 호출 2종을 거부하는 회귀 검사 통과. 메시·발광 재질 검사 및 설치 payload 비교 수행.
- HF2의 실제 발사·피해·XP·SE CTD 해소는 게임 재시험 대기. AE1170 게임 실행도 미확인.
