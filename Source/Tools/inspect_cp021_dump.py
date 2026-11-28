from pathlib import Path
import struct,sys,json
sys.path.insert(0,r'G:/SkyrimDev/TTTD/.work/disasm_deps')
from capstone import Cs,CS_ARCH_X86,CS_MODE_64
p=Path(r'H:/Modding 2/File Mod Skyrim SE/overwrite/SKSE/Plugins/Tullius Ctd Logs/SkyrimDiag_Crash_20261121_105414_626.dmp');b=p.read_bytes();u=lambda f,o:struct.unpack_from(f,b,o)
count,directory=u('<II',8);spans=[];modules=[]
for i in range(count):
 typ,size,rva=u('<III',directory+12*i)
 if typ==9:
  n,offset=u('<QQ',rva)
  for j in range(n):
   start,length=u('<QQ',rva+16+j*16);spans.append((start,length,offset));offset+=length
 if typ==5:
  n=u('<I',rva)[0]
  for j in range(n):
   start,length,offset=u('<QII',rva+4+j*16);spans.append((start,length,offset))
 if typ==4:
  n=u('<I',rva)[0]
  for j in range(n):
   base,length,checksum,time,name=u('<QIIII',rva+4+108*j);chars=u('<I',name)[0];modules.append((b[name+4:name+4+chars].decode('utf-16le'),base,length))
def read(address,length):
 for start,size,offset in spans:
  if start<=address and address+length<=start+size:return b[offset+address-start:offset+address-start+length]
 raise ValueError(hex(address))
base=next(x[1]for x in modules if x[0].lower().endswith('skyrimse.exe'));md=Cs(CS_ARCH_X86,CS_MODE_64)
out=[]
for start,end in [(0x7521f0,0x752610),(0x751430,0x751600)]:
 for i in md.disasm(read(base+start,end-start),base+start):out.append(f'{i.address-base:08X} {i.mnemonic} {i.op_str}')
e=Path(r'G:/SkyrimDev/TTTD/evidence/CP021_ATTACK_CTD_WHEEL');(e/'GAME_DISASSEMBLY.txt').write_text('\n'.join(out));print('\n'.join(out))
