#include "NifFile.hpp"
#include "Particles.hpp"
#include <filesystem>
#include <iostream>
int wmain(int n,wchar_t** a){nifly::NifFile f;if(n!=2||f.Load(std::filesystem::path(a[1])))return 1;auto* d=f.GetHeader().GetBlock<nifly::NiPSysData>(96);if(!d)return 2;std::cout<<"offsets "<<d->subtexOffsets.size()<<"\n";for(auto v:d->subtexOffsets)std::cout<<v.x<<","<<v.y<<","<<v.z<<","<<v.w<<"\n";return 0;}
