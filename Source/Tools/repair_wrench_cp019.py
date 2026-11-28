from pathlib import Path
r=Path(r"G:\SkyrimDev\TTTD")
s=(r/'Source/Dwemer/build_wrench_B.py').read_text(encoding='utf-8').split("for label,pos in [('AERIAL'")[0]
exec(compile(s,'CP019_build_wrench','exec'))
export=(r/'Source/Dwemer/export_wrench_core.py').read_text(encoding='utf-8').replace("OUT=ROOT/'evidence/CP008_CORE_TEST'","OUT=ROOT/'evidence/CP019_EFFECTS_RAPID_WRENCH'")
exec(compile(export,'CP019_export_wrench','exec'))
