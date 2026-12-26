# 드웨머 형태 분석 — 관찰과 함선 적용을 구분
새 함선 기획 확정 문서가 아니라 레퍼런스를 읽는 기준이다.

| 관찰 대상 | 확인한 자료 | 관찰·해석 | 함선 적용 후보 |
|---|---|---|---|
| 자동인형 | steamcenturion.nif, spherecenturion.nif, dwarvenballista.nif | 판금이 관절을 감싸고 동작 공간을 남김. 뾰족한 능선과 굽은 테두리, 고정부·방열 구획이 함께 있음 | 함포 상하축 보호대, 회전부 외피, 선수 장갑의 면 방향 |
| 사각·부채꼴 문 | dwemersmalldoor01.nif, dwemerlargedoor01.nif | 사각 프레임 안의 방사형 격자와 선형 문양. 모든 문이 원형이라는 가정은 틀림 | 함교 창틀·문, 갑판 해치의 프레임과 이음 |
| 석재 외벽 | dwefacadetower01.nif, dwefacadebridge01.nif | 게임 건축 키트에 석재의 질량과 부재 분할이 큼. 청동으로 칠한 벽만으로 설명되지 않음 | 어두운 선체 본체와 금속 보호틀의 역할 분리. 석조 건물을 통째로 선상에 올리지는 않음 |
| 관 | mrkcryptcoffin01.nif, mrkcryptcoffin02.nif | 길쭉한 몸체·뚜껑·둘레 단차를 확인할 수 있음. 로칸이나 드웨머 장례문화와의 직접 연결은 확인하지 못함 | 선체의 어깨·양끝 테이퍼·뚜껑 같은 갑판 테두리라는 창작 해석 |
| 보일러·배관 | dwepipeboiler01.nif, dwepipevalve01.nif, dwepipe1waypiston01.nif | 입구·출구·연결 지점·외피 사이 관계가 있음. 기어와 파이프가 장식처럼 무작위로 달리지 않음 | 동력부와 포대 사이의 제한된 기능 경로, 점검 가능한 소수 배관 |
| 천체·제어 | dweobservatoryarmillary01.nif, dweastrolabearmillary01.nif, Lexicon 계열 | 링·렌즈·정밀 지지부가 한 장치 안에서 결합. 형태만으로 로어상의 작동 원리까지 단정할 수 없음 | 작은 조준기·항법기·동력실 제어 패널 |
| 무기·방패 | dwarvenshield.nif, dwarvensword.nif, dwarvenbattleaxe.nif | 중심 능선·외곽 테두리·절단면·문양의 대비가 전체 윤곽과 연결됨 | 선수 장갑과 포신 외피를 몇 개의 큰 면으로 정리하고 국부 디테일 추가 |
| 블랙리치 | blackreachsun01.nif, 버섯·수정, 웹 환경 자료 | 인공 장치와 발광 생태·동굴 환경이 함께 존재. 버섯의 빛과 드웨머 기계의 빛을 같은 기술로 설명하면 안 됨 | 어둠 속 제한된 발광, 황동과 차가운 환경광의 대비 |
| 원본 표면 | 자체 색상 비교판 (비공개) | 실제 diffuse의 얼룩·재료 구획·문양을 볼 수 있음. 게임 색·광택은 normal·mask·조명에도 영향받음 | 도금 마모, 어두운 틈새, 보호된 면·노출면 차이 |
| 공식 컨셉 | Cook and Becker Dwemer Ruins, Bethesda Adam/제작 글 | 실루엣·생략·분위기의 기준. 컨셉의 모든 요소가 출시 게임에 구현됐다고 간주할 수 없음 | 큰 면을 먼저 잡고 정교한 문양을 구조의 가장자리에 배치 |
| ESO | Dwarven Architecture, Dwemer/Arkthzand Armory | 별도 게임의 구조와 장비 해석. Clockwork City는 드웨머 그 자체로 분류하지 않음 | 다양한 곡면·아치·도금 분할 비교, Skyrim 기준과 구분 |
| 모드 | Pipework Reworked, JS Artifacts, AHO, Aethernautics, Dev Aveza, Dwarven Automatons Pack 등 | 제작자의 확장 해석과 기계·공간 구성 사례. 정설 및 자산 사용 허가는 별도 | 복잡도를 관리하는 구조, 에너지 무기·이동함선 표현 비교 |

## 다음 디자인의 검수 기준 후보
- 색을 지워도 드웨머로 읽히는가: 장갑·프레임·관절·문양 배치로 판단.
- 실루엣과 중간 크기의 구조를 먼저 결정하고 장식 밀도를 더할 것.
- 주포4연장3마디와 조준축은 별도 고정 규격으로 유지.
- 항모의 인상은 넓은 작업갑판에서 가져오되 체급을 넘어선 격납고·도시 구조를 만들지 않을 것.
- 사람과 문, 실제 기준 에셋을 배치해 비례를 검토. 자동 맞춤 렌더판은 축척표가 아님.
- 빛나는 선으로 모든 구조를 대신하지 말 것.
- 관·봉인·로칸의 연결은 창작 설정이라는 표기를 유지할 것.


## 조사 당시의 외부 출처 일부
원문 링크만 수록했습니다. 현재 접근 가능 여부와 각 자료의 이용 조건은 원 출처에서 확인하세요.

- <https://bethesda.net/en/landing/adam>
- <https://www.cookandbecker.com/en/artwork/2304/dwemer-ruins-skyrim-bethesda-softworks.html>
- <https://bethesda.net/en-US/news/concept-to-character-creating-skyrims-artwork>
- <https://elderscrolls.fandom.com/wiki/Dwemer>
- <https://elderscrolls.fandom.com/wiki/Dwarven_Centurion_(Skyrim)>
- <https://elderscrolls.fandom.com/wiki/Dwarven_Sphere_(Skyrim)>
- <https://elderscrolls.fandom.com/wiki/Dwarven_Spider_(Skyrim)>
- <https://elderscrolls.fandom.com/wiki/Dwarven_Ballista>
- <https://elderscrolls.fandom.com/wiki/Blackreach_(Skyrim)>
- <https://elderscrolls.fandom.com/wiki/Tower_of_Mzark>
- <https://elderscrolls.fandom.com/wiki/Mzulft>
- <https://elderscrolls.fandom.com/wiki/Nchardak>
- <https://elderscrolls.fandom.com/wiki/Markarth>
- <https://elderscrolls.fandom.com/wiki/Dwarven_Armor_(Skyrim)>
- <https://elderscrolls.fandom.com/wiki/Aetherium_Forge>
- <https://elderscrolls.fandom.com/wiki/Tonal_Architecture>
