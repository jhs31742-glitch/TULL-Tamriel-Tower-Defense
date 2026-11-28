# 0.2.0 전투 후보 / 게임 확인

기존 DEV 폴더와 전체 이름 ESP를 그대로 사용한다. 설치 payload 25개 파일의 SHA-256이 프로젝트 및 ZIP과 일치한다. 이것은 게임 실행 확인이 아니다.

## 확인 순서
1. SKSE로 실행 후 능력의 TTTD: 터렛 설치를 사용한다. TTTDNative.log에서 0.2.0/runtime, DATA_LOADED bullet=true sound=true, ATTACH를 확인한다. Skyrim 게임 실행은 이 작업에서 수행하지 않았다.
2. 3회 설치로 3기를 만든다. 4번째 설치 시 잔여시간이 가장 짧은 기체가 교체되는지, 중심 간 겹침 방지가 작동하는지 확인한다. 공간이 부족하면 설치를 거부한다. 지면·벽 안전 배치는 아직 없다.
3. 적대 Actor 근처에서 TARGET/FIRST_SHOT과 좌우/상하 조준, 회전 가속·반동, 총구의 발광 형상·사격음·실제 적 체력 감소를 함께 확인한다. 벽을 끼우면 발사 중지, 적 사망 시 다른 적으로 전환해야 한다. 동료에게 의도적으로 적대 상태를 만들지 않는다.
4. 캐릭터 XP를 기록하고 플레이어가 공격하지 않은 상태에서 터렛이 적을 처치하도록 한다. DEATH_AUDIT의 killer=00000014 / playerCredit=true, xpBeforeLastShot 및 xpAfterDeath를 캐릭터 XP 표시와 비교한다. Experience의 피해 기여도 기준에 따라 결과가 달라질 수 있다. 수동 XP 지급은 추가하지 않았다.
5. 터렛별 원형 표시가 위치를 따라가고 약 30초 동안 줄어드는지 확인한다. 메뉴에서 일시정지, 벽/화면 밖에서 숨김, 소멸·셀 이동·사망·불러오기에서 정리를 확인한다. native 수명은 게임 메뉴 일시정지를 제외한 실제 시간이며 저프레임에도 감소량을 버리지 않는다.
6. 동일 후보를 AE 1.6.1170의 별도 환경에서 맞는 SKSE/Address Library 및 PrismaUI와 시험한다. 현재 로컬 VFS에서는 SE 1.5.97 Address Library만 확인했다.

## 정적 확인 완료
- C++ Release 빌드, Query/Version/Load export, 네이티브 선언 4개와 DLL manifest pairing.
- Papyrus 관리 스크립트 및 native 선언 컴파일.
- 실제 SDK NiMatrix3를 사용한 4200 조준 사례, 상하각 제한, 숙련도 배율.
- SVG 타이머 DOM의 세 슬롯·비율·초·정리 검사. 실제 Prisma 렌더링은 미검증.
- 기존 23 shape의 수정된 삼각형/좌표 보존, 총구 flash 3개 부모·기본 숨김, DDS full mip 및 texture 경로 검사.

## 다음 단계
플레이어 마법 피격 볼륨 / 최초 속성 고정 / 붉은 화염·흰 냉기·푸른 번개 / 속성 투사체 / 수명 갱신은 DESIGN_DIRECTION_KO.md의 CP004이다. 이번 후보에는 없다.
