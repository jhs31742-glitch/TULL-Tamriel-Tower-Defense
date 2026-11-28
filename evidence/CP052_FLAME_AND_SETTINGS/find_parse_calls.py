exec(open('G:/SkyrimDev/TTTD/evidence/CP052_FLAME_AND_SETTINGS/inspect_historic_dump.py').read().split('for rv in')[0]);buf.move(m.baseaddress);raw=buf.read(0x15088ec)
for at in range(len(raw)-5):
 if raw[at]==0xe8 and at+5+struct.unpack_from('<i',raw,at+1)[0]==0xd38f80:
  print('CALLSITE',hex(at))
  for i in cs.disasm(raw[at-30:at+55],m.baseaddress+at-30):print(hex(i.address-m.baseaddress),i.mnemonic,i.op_str)
