"""Source regression tripwires paired with compiled adapter tests, not a runtime proof."""
import re,json
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP003_HF2_FIRE_CTD'
def forbidden(text):
    return {'direct_primary_object_AV_call':bool(re.search(r'\b(?:p|player|actor)->GetActorValue\s*\(',text)),
            'SDK_sound_position_vector_ABI':bool(re.search(r'\bh\.SetPosition\s*\(',text))}
before=forbidden((E/'BEFORE/plugin.cpp').read_text())
after=forbidden((ROOT/'Source/Native/plugin.cpp').read_text())
assert all(before.values()) and not any(after.values())
adapter=(ROOT/'Source/Native/engine_adapters.hpp').read_text()
assert 'AsActorValueOwner()' in adapter and 'RE::BSSoundHandle*,float,float,float' in adapter
result={'status':'PASS','bad_baseline_detected':before,'current_forbidden_paths':after,'compiled_adapter_test':'separate TTTDMathTests log','game_retest':'PENDING'}
(E/'ENGINE_CONTRACTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
