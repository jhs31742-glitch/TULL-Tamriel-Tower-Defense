exec(open('G:/SkyrimDev/TTTD/evidence/CP052_FLAME_AND_SETTINGS/inspect_historic_dump.py').read().split('for rv in')[0]);buf.move(m.baseaddress);raw=buf.read(0x15088ec)
import re
for match in re.finditer(rb'\xff[\x90-\x97]\xf0\x01\x00\x00',raw):
 at=match.start();near=raw[max(0,at-70):at+80]
 if 0xc00000<at<0xe50000:
  print('CALLSITE',hex(at))
  for i in cs.disasm(near,m.baseaddress+max(0,at-70)):print(hex(i.address-m.baseaddress),i.mnemonic,i.op_str)
