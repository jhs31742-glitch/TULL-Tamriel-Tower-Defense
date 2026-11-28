"""Package the reviewed runtime tree and verify every deployed payload byte."""
from pathlib import Path
import hashlib,json,zipfile,struct,shutil,subprocess,sys
VERSION='0.2.0-hf1'
ROOT=Path(r'G:\SkyrimDev\TTTD');DATA=ROOT/'assets/Data'
INSTALL=Path(r'H:\Modding 2\File Mod Skyrim SE\mods\TULL Tamriel Tower Defense - DEV')
EVIDENCE=ROOT/'evidence/CP003_HF1_SPAWN_CTD'
for verifier in ('verify_generated_shaders.py','verify_combat_assets.py'):
    with (EVIDENCE/(verifier+'.log')).open('w',encoding='utf-8') as log:
        subprocess.run([sys.executable,str(ROOT/'Source/Tools'/verifier)],check=True,stdout=log,stderr=subprocess.STDOUT)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
sdk=Path(r'G:\SkyrimDev\BasicAttackMagic\lib\commonlibsse-ng')
deps=Path(r'G:\SkyrimDev\BasicAttackMagic\build\msvc\vcpkg_installed\x64-windows-static-md')
notices=[f'TULL Tamriel Tower Defense {VERSION} — dependency notices\n',
 'CALL TO ARMS WAV and MagMuzzle assets: user-authorized local reuse. No public redistribution rights inferred. Source hashes: project references/CallToArms/PROVENANCE.json.\n',
 'PrismaUI API header copied from the local 1.4.1 framework under its explicit modder API copy instruction. PrismaUI runtime is not bundled.\n']
for name,path in [('CommonLibSSE NG',sdk/'LICENSE'),('spdlog',deps/'share/spdlog/copyright'),('fmt',deps/'share/fmt/copyright')]:
    notices.extend([f'\n--- {name} ---\n',path.read_text(encoding='utf-8')])
(DATA/'THIRD_PARTY_NOTICES.txt').write_text('\n'.join(notices),encoding='utf-8')
shutil.copy2(DATA/'THIRD_PARTY_NOTICES.txt',INSTALL/'THIRD_PARTY_NOTICES.txt')
assert not (DATA/'TTTD.esp').exists() and not (INSTALL/'TTTD.esp').exists()
assert struct.unpack('<I',(DATA/'SEQ/TULL Tamriel Tower Defense.seq').read_bytes())[0]==0x02000803
files=sorted(p for p in DATA.rglob('*') if p.is_file())
manifest=[]
for path in files:
    rel=path.relative_to(DATA);installed=INSTALL/rel
    assert installed.is_file(),f'Not deployed: {rel}'
    assert digest(path)==digest(installed),f'Deployment differs: {rel}'
    manifest.append({'path':rel.as_posix(),'size':path.stat().st_size,'sha256':digest(path),'installed_identical':True})
release=ROOT/f'releases/TULL Tamriel Tower Defense - {VERSION} Combat Candidate.zip'
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for path in files:z.write(path,path.relative_to(DATA).as_posix())
with zipfile.ZipFile(release) as z:
    assert z.testzip() is None
    for entry in manifest:assert hashlib.sha256(z.read(entry['path'])).hexdigest()==entry['sha256']
(EVIDENCE/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
dependencies={str(p):digest(p) for p in [sdk/'README.md',sdk/'include/RE/P/Projectile.h',sdk/'include/RE/P/PlayerCharacter.h',Path(r'G:\SkyrimDev\BasicAttackMagic\build\msvc\commonlibsse-ng\CommonLibSSE.lib'),ROOT/'Source/Native/PrismaUI_API.h']}
result={'version':VERSION,'installed_folder':str(INSTALL),'payload_files':len(files),'all_installed_payload_hashes_match':True,'release':str(release),'release_sha256':digest(release),'cpp_release_build':'UNCHANGED_FROM_0.2.0_PASS','papyrus_controller_and_native_compile':'UNCHANGED_FROM_0.2.0_PASS','sdk_math_cases_previous_build':4200,'timer_dom_previous_build':'PASS','nif_and_texture_dependencies':'PASS','generated_glow_shader_regression':'PASS; old 4 generated shapes rejected; new 4 accepted','normal_map':'1024x1024 BC3 with 11 mipmaps; material-specific specular alpha','exports':'UNCHANGED Query, Version, Load','live_esp_records':8,'runtime_game_validation':{'SE1597_previous_0.2.0':'DLL_LOAD_CONFIRMED; CTD_ON_SPAWN_RENDER_HTFlashGeometry2','SE1597_this_HF1':'PENDING_RETEST','AE1170':'NOT_RUN','combat_damage':'NOT_RUN','kill_credit':'NOT_RUN','character_XP_change':'NOT_RUN','Prisma_view_previous_0.2.0':'LOAD_CONFIRMED; position untested'},'elemental_hit_and_conversion':'FUTURE_CP004_NOT_IMPLEMENTED','dependencies_read_only':dependencies}
(EVIDENCE/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='dependencies_read_only'},ensure_ascii=False,indent=2))
