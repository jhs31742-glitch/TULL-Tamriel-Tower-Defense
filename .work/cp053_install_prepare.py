from pathlib import Path
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP053_FLAME_CP038_RESTORE'
s=(r/'evidence/CP052_FLAME_AND_SETTINGS/install.py').read_text(encoding='utf-8')
s=s.replace('CP052_FLAME_AND_SETTINGS','CP053_FLAME_CP038_RESTORE').replace('RELEASE_NOTES_CP052','RELEASE_NOTES_CP053').replace('0.6.18-cp052','0.6.19-cp053').replace('.cp052-stage','.cp053-stage').replace('evidence/CP051_ATTACK_PRESENTATION/UPDATE_STAGE','evidence/CP052_FLAME_AND_SETTINGS/UPDATE_STAGE')
s=s.replace("for name in ['panel.html','panel.js','panel-preview.js','panel-i18n.js']:","for name in []:")
s=s.replace("assert json.loads((e/'VERIFICATION.json').read_text())['status']=='PASS'", "assert json.loads((e/'VERIFICATION.json').read_text())['status']=='PASS'\nfor build in ['native','native-public']:assert '100% tests passed' in (e/f'TEST_{build}.log').read_text(encoding='utf-8-sig')")
a=s.index(" banner='");b=s.index("\n for name in ['README_KO.md'",a)
s=s[:a]+" banner='> **DEV 0.6.19-cp053 / 2026-11-28:** 사용자 지정 CP038 성공본의 Flame.nif/DDS/외부 연결5개 및 화염 시작·중지·배치 계약 복구. 충전·홀로그램·설정·곡사포·전투 수치 보존. 빌드·복원 대조 완료, 새 게임 화면 확인 전. evidence/CP053_FLAME_CP038_RESTORE/AUDIT_KO.md 참조.\\n\\n'"+s[b:]
s=s.replace("UI='1600x900/1280x720 PASS'", "UI='UNCHANGED from CP052; no new UI test claimed'").replace("FLAME_OUTPUT_UNVERIFIED", "CP038_FLAME_RESTORED; NEW_RUNTIME_UNVERIFIED")
(e/'install.py').write_text(s,encoding='utf-8')
print('CP053 install script prepared with CP052 cumulative stage and no UI edits')
