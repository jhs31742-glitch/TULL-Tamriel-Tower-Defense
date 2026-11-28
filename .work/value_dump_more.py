from pathlib import Path
import sys,struct,logging
sys.path[:0]=['G:/SkyrimDev/TTTD/.work/diag_deps','G:/SkyrimDev/TTTD/.work/disasm_deps'];from minidump.minidumpfile import MinidumpFile;from capstone import Cs,CS_ARCH_X86,CS_MODE_64
logging.disable(logging.CRITICAL);d=MinidumpFile.parse('G:/SkyrimDev/TTTD/evidence/CP027_HANG_DIAG/SkyrimDiag_Hang_20261121_205201_019.dmp');buf=d.get_reader().get_buffered_reader();m=next(m for m in d.modules.modules if m.name.lower().endswith('skyrimse.exe'));print(hex(m.baseaddress));cs=Cs(CS_ARCH_X86,CS_MODE_64)
for rv in [0xd38b80,0xd38be0,0xd38c40,0xd38c80]:
 try:
  buf.move(m.baseaddress+rv);raw=buf.read(512)
  for i in cs.disasm(raw,m.baseaddress+rv):
   print(hex(i.address-m.baseaddress),i.mnemonic,i.op_str)
   if i.mnemonic=='ret':break
 except Exception as x:print(type(x).__name__,str(x)[:200])

