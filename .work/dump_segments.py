exec(open('G:/SkyrimDev/TTTD/evidence/CP052_FLAME_AND_SETTINGS/inspect_historic_dump.py').read().split('for rv in')[0])
for seg in d.memory_segments.memory_segments:
 if m.baseaddress<=seg.start_virtual_address<m.baseaddress+0x1700000:
  print(hex(seg.start_virtual_address-m.baseaddress),hex(seg.size))
