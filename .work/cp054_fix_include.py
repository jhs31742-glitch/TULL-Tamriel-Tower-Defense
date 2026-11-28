from pathlib import Path
r=Path('G:/SkyrimDev/TTTD');p=r/'Source/Native/plugin.cpp';s=p.read_text(encoding='utf-8').replace('#include "flame_visual_math.hpp"\n','');p.write_text('#include "flame_visual_math.hpp"\n'+s,encoding='utf-8')
e=r/'evidence/CP054_FG_VISIBLE_FLAME';s=(r/'evidence/CP046_ART_BINDING_AND_PARTICLES/CMakeLists.txt').read_text();s=s.replace('TTTD_ParticleAudit','TTTD_AtlasAudit').replace('particle_audit','atlas_audit');(e/'CMakeLists.txt').write_text(s)
(e/'atlas_audit.cpp').write_text('''#include "NifFile.hpp"
#include "Particles.hpp"
#include <filesystem>
#include <iostream>
int wmain(int n,wchar_t** a){nifly::NifFile f;if(n!=2||f.Load(std::filesystem::path(a[1])))return 1;auto* d=f.GetHeader().GetBlock<nifly::NiPSysData>(96);if(!d)return 2;std::cout<<"offsets "<<d->subtexOffsets.size()<<"\\n";for(auto v:d->subtexOffsets)std::cout<<v.x<<","<<v.y<<","<<v.z<<","<<v.w<<"\\n";return 0;}
''')
