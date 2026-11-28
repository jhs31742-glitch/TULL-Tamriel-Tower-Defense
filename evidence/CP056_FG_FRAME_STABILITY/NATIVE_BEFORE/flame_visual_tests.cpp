#include "flame_visual_math.hpp"
#include <iostream>
#include <fstream>
#include <cassert>
int main(int argc,char** argv){using namespace tttd::flameVisual;unsigned checked=0;for(float range:{900.f,1110.f})for(unsigned t=0;t<720;++t)for(unsigned i=0;i<count;++i){auto s=sample(i,t/120.f,range);assert(std::isfinite(s.x)&&std::isfinite(s.y)&&std::isfinite(s.z));assert(s.opacity>=0&&s.opacity<=.58f&&s.frame<32);assert(s.y>=0&&s.y<=range);if(s.opacity>0){assert(s.width>0&&s.height>0);assert(std::hypot(s.x,s.z)+s.width*.5f<range*.42f);}++checked;}
assert(sample(0,.55f,900).opacity==0);assert(sample(5,0,900).opacity==0);assert(sample(0,.3f,0).opacity==0);assert(sample(100,.3f,900).opacity==0);auto a=sample(3,.31f,900),b=sample(3,.31f,1110);assert(std::abs(a.x/900-b.x/1110)<.00001f);auto c=sample(4,.31f,900);assert(a.x!=c.x&&a.roll!=c.roll);
if(argc==2){std::ofstream out(argv[1]);out<<"[";bool comma=false;for(float time:{.16f,.45f,.8f,1.15f})for(unsigned i=0;i<count;++i){auto s=sample(i,time,900);if(comma)out<<",";comma=true;out<<"{\"time\":"<<time<<",\"i\":"<<i<<",\"x\":"<<s.x<<",\"y\":"<<s.y<<",\"z\":"<<s.z<<",\"width\":"<<s.width<<",\"height\":"<<s.height<<",\"opacity\":"<<s.opacity<<",\"roll\":"<<s.roll<<",\"frame\":"<<s.frame<<"}";}out<<"]";}
std::cout<<"FG independent patch motion, fade, range bounds and scaling: "<<checked<<" samples PASS\n";}
