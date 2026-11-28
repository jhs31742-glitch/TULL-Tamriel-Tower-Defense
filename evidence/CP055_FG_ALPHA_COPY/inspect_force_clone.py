exec(open('G:/SkyrimDev/TTTD/evidence/CP052_FLAME_AND_SETTINGS/inspect_historic_dump.py').read().split('for rv in')[0]);buf.move(m.baseaddress);raw=buf.read(0x15088ec)
# NiAlphaProperty::CreateClone tests the engine's forced-deep-clone flag.
flag=0xc679dd+0x23aabf3
print('force_clone_flag_RVA',hex(flag))
for at in range(len(raw)-7):
 if raw[at:at+2]==b'\xc6\x05' and at+7+struct.unpack_from('<i',raw,at+2)[0]==flag:
  print('FLAG_WRITE',hex(at))
  for i in cs.disasm(raw[at-24:at+130],m.baseaddress+at-24):
   print(hex(i.address-m.baseaddress),i.mnemonic,i.op_str)
   if i.mnemonic=='ret':break
