#include "G:/SkyrimDev/TTTD/Source/Native/hologram_layout.hpp"
#include <fstream>
#include <iterator>
#include <iostream>
int main(int n,char** a){try{if(n!=3)return 1;auto read=[](const char* p){std::ifstream f(p,std::ios::binary);return std::string(std::istreambuf_iterator<char>(f),{});};auto x=tttd::hologram::parseLayout(read(a[1])),y=tttd::hologram::parseLayout(read(a[2]));for(unsigned i=0;i<2;++i){auto& p=x.views[i];auto& q=y.views[i];if(p.position!=q.position||p.rotation!=q.rotation||p.size!=q.size||p.scale!=q.scale)return 2;for(unsigned c=0;c<3;++c)for(unsigned r=0;r<3;++r)if(std::abs(p.axes[c][r]-q.axes[c][r])>1e-5f)return 3;}std::cout<<"PASS native loader accepts user library and normalized layout; positions, rotations, sizes, scales and bases agree\n";return 0;}catch(const std::exception& e){std::cerr<<e.what();return 99;}}
