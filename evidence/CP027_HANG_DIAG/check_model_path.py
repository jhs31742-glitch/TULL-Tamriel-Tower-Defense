from pathlib import Path
import sys,json
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/disasm_deps')
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/diag_deps')
import pefile
from minidump.minidumpfile import MinidumpFile
from capstone import Cs,CS_ARCH_X86,CS_MODE_64
p=pefile.PE('H:/Modding 2/STOCK GAME/Skyrim Special Edition/SkyrimSE.exe');cs=Cs(CS_ARCH_X86,CS_MODE_64)
d=MinidumpFile.parse(str(Path(__file__).parent/'SkyrimDiag_Hang_20261121_205201_019.dmp'));reader=d.get_reader().get_buffered_reader();game=next(m for m in d.modules.modules if m.name.lower().endswith('skyrimse.exe'))
out=[]
for label,rva,size in [('threadGate',0xC44020,128),('DemandFastBranch',0xD2EE20,420),('formatRoutine',0xC444C0,220)]:
 out.append(label)
 reader.move(game.baseaddress+rva)
 for i in cs.disasm(reader.read(size),rva):out.append(f'{i.address:08X} {i.mnemonic} {i.op_str}')
out.append('prefix string @1539FB8: '+repr(p.get_data(0x1539FB8,80).split(b'\0')[0]))
text='\n'.join(out);Path(__file__).with_suffix('.txt').write_text(text,encoding='utf-8');print(text)
