"""A constant white emissive map, standard-library PNG writer (no external imaging dependency)."""
import struct,zlib
from pathlib import Path
def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
out=Path(r'G:\SkyrimDev\TTTD\evidence\CP003_COMBAT\TTTD_Flash_d.png')
out.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',4,4,8,6,0,0,0))+chunk(b'IDAT',zlib.compress((b'\x00'+b'\xff'*16)*4))+chunk(b'IEND',b''))
