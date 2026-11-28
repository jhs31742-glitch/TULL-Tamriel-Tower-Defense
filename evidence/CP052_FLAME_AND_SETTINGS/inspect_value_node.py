from pathlib import Path
import struct,sys
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/disasm_deps');from capstone import Cs,CS_ARCH_X86,CS_MODE_64
p=Path('H:/Modding 2/STOCK GAME/Skyrim Special Edition/SkyrimSE.exe');b=p.read_bytes();pe=struct.unpack_from('<I',b,60)[0];count=struct.unpack_from('<H',b,pe+6)[0];sz=struct.unpack_from('<H',b,pe+20)[0];base=struct.unpack_from('<Q',b,pe+24+24)[0];secs=[]
for i in range(count):
 at=pe+24+sz+40*i;vs,va,rs,raw=struct.unpack_from('<4I',b,at+8);secs.append((va,vs,raw,rs))
def rva(off):
 for va,vs,raw,rs in secs:
  if raw<=off<raw+rs:return va+off-raw
 raise ValueError(off)
def off(rv):
 for va,vs,raw,rs in secs:
  if va<=rv<va+max(vs,rs):return raw+rv-va
 raise ValueError(hex(rv))
def findall(s):
 at=0
 while True:
  at=b.find(s,at)
  if at<0:return
  yield at;at+=1
md=Cs(CS_ARCH_X86,CS_MODE_64)
for name in ['BSValueNode']:
 desc=b.index(('.?AV'+name+'@@').encode())-16;dr=rva(desc);print('descriptor',hex(dr))
 for hit in findall(struct.pack('<I',dr)):
  col=hit-12
  if col<0 or struct.unpack_from('<I',b,col)[0]!=1:continue
  if struct.unpack_from('<I',b,col+20)[0]!=rva(col):continue
  for v in findall(struct.pack('<Q',base+rva(col))):
   print('vtable',hex(rva(v+8)))
   for slot in [0x19,0x1e,0x30,0x35]:
    target=struct.unpack_from('<Q',b,v+8+slot*8)[0];print('SLOT',hex(slot),'target',hex(target));fo=off(target-base)
    for ins in md.disasm(b[fo:fo+420],target):
     print(f'{ins.address:x}: {ins.mnemonic} {ins.op_str}')
     if ins.mnemonic=='ret':break
