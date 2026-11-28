exec(open('G:/SkyrimDev/TTTD/evidence/CP055_FG_ALPHA_COPY/inspect_force_clone.py').read().split('for at in')[0])
import re
for match in re.finditer(rb'\x88[\x05\x0d\x15\x1d\x25\x2d\x35\x3d]....',raw,re.S):
 at=match.start()
 if at+6+struct.unpack_from('<i',raw,at+2)[0]!=flag:continue
 print('REGISTER_FLAG_WRITE',hex(at))
 for i in cs.disasm(raw[at-20:at+90],m.baseaddress+at-20):
  print(hex(i.address-m.baseaddress),i.mnemonic,i.op_str)
  if i.mnemonic=='ret':break
