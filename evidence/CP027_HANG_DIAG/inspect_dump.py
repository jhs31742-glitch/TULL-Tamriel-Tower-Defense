from pathlib import Path
import sys,json,struct,logging
sys.path[:0]=['G:/SkyrimDev/TTTD/.work/diag_deps','G:/SkyrimDev/TTTD/.work/disasm_deps']
from minidump.minidumpfile import MinidumpFile
from capstone import Cs,CS_ARCH_X86,CS_MODE_64
logging.disable(logging.CRITICAL)
e=Path(__file__).parent;d=MinidumpFile.parse(str(e/'SkyrimDiag_Hang_20261121_205201_019.dmp'));reader=d.get_reader();buf=reader.get_buffered_reader();cs=Cs(CS_ARCH_X86,CS_MODE_64)
def module(address):
 for m in d.modules.modules:
  if m.baseaddress<=address<m.baseaddress+m.size:return Path(m.name).name+'+'+hex(address-m.baseaddress)
 return hex(address)
def read(address,size):
 try:buf.move(address);return buf.read(size)
 except Exception:return b''
infos={i.ThreadId:i for i in d.thread_info.infos} if d.thread_info else {}
rows=[]
for t in d.threads.threads:
 c=t.ContextObject;name=module(c.Rip);info=infos.get(t.ThreadId);row={'tid':t.ThreadId,'rip':name,'cpu_total_s':(info.KernelTime+info.UserTime)/1e7 if info else None}
 if name.startswith(('SkyrimSE.exe+','TTTDNative.dll+')) or t.ThreadId in [219420,207728,199580,230008]:
  raw=read(c.Rip,120);row['code_at_rip']=[i.mnemonic+' '+i.op_str for i in cs.disasm(raw,c.Rip)]
  stack=read(c.Rsp,1024);row['stack_candidates_not_unwound']=[{'at':hex(j),'value':module(struct.unpack_from('<Q',stack,j)[0])} for j in range(0,len(stack)-7,8) if '+' in module(struct.unpack_from('<Q',stack,j)[0])][:30]
  row['registers']={k:hex(getattr(c,k)) for k in ['Rip','Rsp','Rax','Rcx','Rdx','R8','R9','Rsi','Rdi','Rbx','Rbp','R12','R13','R14','R15']}
 rows.append(row)
(e/'THREAD_RIP_SCAN.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print(json.dumps([r for r in rows if 'code_at_rip' in r],indent=2))
