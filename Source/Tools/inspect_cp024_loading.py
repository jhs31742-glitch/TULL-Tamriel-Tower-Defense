from pathlib import Path
import struct,sys,json
sys.path.insert(0,r'G:/SkyrimDev/TTTD/.work/disasm_deps')
import pefile
from capstone import Cs,CS_ARCH_X86,CS_MODE_64
e=Path(r'G:/SkyrimDev/TTTD/evidence/CP024_COMBAT_CORE')
f=Path(r'H:/Modding 2/File Mod Skyrim SE/mods/Address Library for SKSE Plugins/SKSE/Plugins/version-1-5-97-0.bin').open('rb');rd=lambda fmt:struct.unpack(fmt,f.read(struct.calcsize(fmt)))[0]
fmt=rd('<I');version=struct.unpack('<IIII',f.read(16));name=f.read(rd('<I'));ptr=rd('<I');count=rd('<I');ids={};prev_id=prev_off=0
def decode(kind,previous):
 if kind==0:return rd('<Q')
 if kind==1:return previous+1
 if kind==2:return previous+rd('<B')
 if kind==3:return previous-rd('<B')
 if kind==4:return previous+rd('<H')
 if kind==5:return previous-rd('<H')
 if kind==6:return rd('<H')
 if kind==7:return rd('<I')
 raise ValueError(kind)
for i in range(count):
 typ=rd('<B');ident=decode(typ&15,prev_id);offset=decode((typ>>4)&7,prev_off//ptr if typ&128 else prev_off);offset=offset*ptr if typ&128 else offset;ids[ident]=offset;prev_id,prev_off=ident,offset
pe=pefile.PE(r'H:/Modding 2/STOCK GAME/Skyrim Special Edition/SkyrimSE.exe');imagebase=pe.OPTIONAL_HEADER.ImageBase
b=Path(r'G:/SkyrimDev/TTTD/evidence/CP021_ATTACK_CTD_WHEEL/Incident.dmp').read_bytes();u=lambda fmt,o:struct.unpack_from(fmt,b,o);count,directory=u('<II',8);spans=[]
for i in range(count):
 typ,size,rva=u('<III',directory+12*i)
 if typ==9:
  n,off=u('<QQ',rva)
  for j in range(n):start,length=u('<QQ',rva+16+j*16);spans.append((start,length,off));off+=length
 if typ==5:
  for j in range(u('<I',rva)[0]):start,length,off=u('<QII',rva+4+j*16);spans.append((start,length,off))
base=0x7ff69b380000
def read(rva,length):
 for start,size,off in spans:
  if start<=base+rva and base+rva+length<=start+size:return b[off+base+rva-start:off+base+rva-start+length]
 raise ValueError(hex(rva))
targets={'Demand':ids[74040], 'GenericLoad':0x28FB90, 'DemandEntry':0xD2EFE0, 'ProjectileLoad3D':0x74C290, 'AssignRoot':0x19CE40, 'Launch':ids[42928], 'Initialize':0x754DC0, 'ManagerAdd':0x749A90}
targets['ProjectileSet3D']=struct.unpack('<Q',pe.get_data(ids[264058]+0x6C*8,8))[0]-imagebase
md=Cs(CS_ARCH_X86,CS_MODE_64);out=[]
for name,rva in targets.items():
 length=next((x.struct.EndAddress-rva for x in pe.DIRECTORY_ENTRY_EXCEPTION if x.struct.BeginAddress==rva),400)
 out.append(f'=== {name} {rva:08X} size={length} ===')
 out.extend(f'{i.address-base:08X} {i.mnemonic} {i.op_str}'for i in md.disasm(read(rva,length),base+rva))
(e/'LOADING_DISASSEMBLY.txt').write_text('\n'.join(out));print(json.dumps(targets,indent=2));print('\n'.join(out[:90]))







