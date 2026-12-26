#include "summon_charges.hpp"
#include "detonation_math.hpp"
#include "redeploy_formation.hpp"
#include <limits>
int main(){using namespace tttd::summon;State s;s.sync(15);if(!s.valid()||s.available(0)!=5||s.available(2)!=2)return 1;
 auto a=s.reserve(0);s.tick(15);auto b=s.reserve(0);if(!a||!b||*a==*b)return 2;s.tick(6);if(s.available(0)!=4||s.remaining[0][*b]!=15)return 3;
 s.refund(0,*b);if(s.available(0)!=5)return 4;auto h=s.reserve(1);s.sync(15);if(s.available(1)!=1)return 5;s.tick(52.5f);if(s.available(1)!=1)return 6;s.tick(15);if(s.available(1)!=2)return 7;
 State saved=s;if(!saved.valid())return 8;saved.remaining[0][0]=std::numeric_limits<float>::quiet_NaN();if(saved.valid())return 9;State locked;if(locked.reserve(0))return 10;
 for(unsigned k=0;k<4;++k){State t;t.sync(15);for(unsigned i=0;i<maximum[k];++i)if(!t.reserve(k))return 11;if(t.reserve(k))return 12;t.tick(cooldown[k]);if(t.available(k)!=1)return 16;t.tick(fullTime[k]-cooldown[k]);if(t.available(k)!=maximum[k])return 13;}if(std::abs(tttd::detonationDamage(160,300)-230)>0.001f||tttd::detonationRadius!=280)return 14;auto f=tttd::redeployFormation(3,160);if(f[0].forward!=160||f[1].forward!=-80||f[1].right>=0||f[2].right<=0)return 15;return 0;}
