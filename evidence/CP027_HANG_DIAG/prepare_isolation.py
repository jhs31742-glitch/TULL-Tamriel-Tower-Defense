from pathlib import Path
import hashlib,json
e=Path(__file__).parent;src=e/'CANDIDATE_SOURCE/Native';p=src/'approved_vfx.inl';s=p.read_text(encoding='utf-8-sig');start=s.index('void buff(Slot& slot,unsigned index,float dt){');end=s.index('\nvoid tick(float dt,RE::NiCamera* cam){',start)
s=s[:start]+'''// Diagnostic isolation: gameplay healing/overdrive is intentionally untouched.
void buff(Slot& slot,unsigned,float){
 static bool reported=false;
 if(slot.buff.left>0&&!reported){reported=true;SKSE::log::warn("CP027_ISOLATION surface_shader=SKIPPED gameplay_buff=UNCHANGED diagnosis=UNCONFIRMED");}
}
'''+s[end:];p.write_text(s,encoding='utf-8')
p=src/'plugin.cpp';s=p.read_text(encoding='utf-8-sig');s=s.replace('TTTDNative 0.5.9 runtime={}','TTTDNative CP027-ISOLATION (0.6.1-cp026 base) runtime={}');p.write_text(s,encoding='utf-8')
base=Path('G:/SkyrimDev/TTTD/Source/Native');delta=[f.name for f in src.iterdir() if f.is_file() and hashlib.sha256(f.read_bytes()).digest()!=hashlib.sha256((base/f.name).read_bytes()).digest()]
assert set(delta)=={'approved_vfx.inl','plugin.cpp'}
(e/'CANDIDATE_DELTA.json').write_text(json.dumps({'modified':delta,'scope':'Only surface shader submission excluded; startup identification clarified. No installation or ESP edits.','runtime':'NOT_RUN','cause':'NOT_CONFIRMED'},indent=2),encoding='utf-8')
print(delta)
