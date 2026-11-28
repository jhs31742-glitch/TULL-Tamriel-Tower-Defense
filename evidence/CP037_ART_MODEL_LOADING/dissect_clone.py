from pathlib import Path
scope={};exec(Path('G:/SkyrimDev/TTTD/Source/Tools/inspect_cp022_loading.py').read_text().split('targets=')[0],scope)
struct=scope['struct'];pe=scope['pe'];ids=scope['ids'];imagebase=scope['imagebase'];read=scope['read'];base=scope['base'];md=scope['Cs'](scope['CS_ARCH_X86'],scope['CS_MODE_64']);out=[];targets={}
for name,ident,slots in [('CloneTask',233410,range(7)),('ModelEffect',257844,[0x28,0x36]),('ArtObject',233406,[0x13])]:
 for slot in slots:targets[f'{name}_{slot:X}']=struct.unpack('<Q',pe.get_data(ids[ident]+slot*8,8))[0]-imagebase
targets['Demand']=ids[74040]
for name,rva in targets.items():
 size=next((x.struct.EndAddress-rva for x in pe.DIRECTORY_ENTRY_EXCEPTION if x.struct.BeginAddress==rva),300);out.append(f'=== {name} {rva:08X} size={size} ===')
 try:out.extend(f'{i.address-base:08X} {i.mnemonic} {i.op_str}' for i in md.disasm(read(rva,size),base+rva))
 except ValueError:out.append('NOT_CAPTURED')
e=Path(__file__).parent;(e/'CLONE_DISASSEMBLY.txt').write_text('\n'.join(out));print('\n'.join(out))
