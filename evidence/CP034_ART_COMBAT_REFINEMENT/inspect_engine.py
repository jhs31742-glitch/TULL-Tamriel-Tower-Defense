from pathlib import Path
import sys,struct
sys.path.insert(0,r'G:/SkyrimDev/TTTD/.work/disasm_deps')
import pefile
from capstone import Cs,CS_ARCH_X86,CS_MODE_64
p=pefile.PE(r'H:/Modding 2/STOCK GAME/Skyrim Special Edition/SkyrimSE.exe')
md=Cs(CS_ARCH_X86,CS_MODE_64)
dump=Path(r'G:/SkyrimDev/TTTD/evidence/CP021_ATTACK_CTD_WHEEL/Incident.dmp').read_bytes()
u=lambda fmt,o:struct.unpack_from(fmt,dump,o)
count,directory=u('<II',8);spans=[];base=0x7ff69b380000
for i in range(count):
    typ,size,rva=u('<III',directory+12*i)
    if typ==9:
        n,off=u('<QQ',rva)
        for j in range(n):
            start,length=u('<QQ',rva+16+j*16);spans.append((start,length,off));off+=length
    if typ==5:
        for j in range(u('<I',rva)[0]):
            start,length,off=u('<QII',rva+4+j*16);spans.append((start,length,off))
def read(a,n):
    for start,size,off in spans:
        if start<=base+a and base+a+n<=start+size:return dump[off+base+a-start:off+base+a-start+n]
    return b''
output=[]
scope={}
exec(Path(r'G:/SkyrimDev/TTTD/Source/Tools/inspect_cp024_loading.py').read_text().split('pe=pefile.PE')[0],scope)
vtable_out=[]
for label,ident in [('Arrow',263776),('Missile',263942)]:
    for slot in [0xB7,0xBE,0xC0]:
        table=scope['ids'][ident]
        address=struct.unpack('<Q',p.get_data(table+slot*8,8))[0]-p.OPTIONAL_HEADER.ImageBase
        length=next((x.struct.EndAddress-address for x in p.DIRECTORY_ENTRY_EXCEPTION if x.struct.BeginAddress==address),256)
        vtable_out.append(f'{label} slot={slot:X} rva={address:X}')
        vtable_out.extend(f'{x.address:08X} {x.mnemonic} {x.op_str}' for x in md.disasm(read(address,length),address))
Path(__file__).with_name('ENGINE_VTABLE_ENTRIES.txt').write_text('\n'.join(vtable_out))
for row in p.DIRECTORY_ENTRY_EXCEPTION:
    a,b=row.struct.BeginAddress,row.struct.EndAddress
    if not 0x730000<=a<0x770000:continue
    instructions=list(md.disasm(read(a,b-a),a))
    indices=[i for i,x in enumerate(instructions) if any(z in x.op_str for z in ('+ 0x190]', '+ 0x1c0]'))]
    if a==0x74f650:
        Path(__file__).with_name('ENGINE_TARGET_PICK.txt').write_text('\n'.join(f'{x.address:08X} {x.mnemonic} {x.op_str}' for x in instructions))
    if indices:
        output.append(f'FUNCTION {a:08X}..{b:08X}')
        included=set()
        for i in indices:
            for k in range(max(0,i-9),min(len(instructions),i+10)):
                if k not in included:
                    x=instructions[k];output.append(f'{x.address:08X} {x.mnemonic} {x.op_str}');included.add(k)
Path(__file__).with_name('ENGINE_PROJECTILE_FIELDS.txt').write_text('\n'.join(output))
print('\n'.join(output))
