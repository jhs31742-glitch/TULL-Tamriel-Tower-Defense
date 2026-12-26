#include "action_policy.hpp"
#include "detonation_math.hpp"
#include "summon_charges.hpp"
#include <iostream>
int main(){
 for(auto cause:{"wheel_f","destroyed","wrench_power"})if(!tttd::action::explodes(cause))return 1;
 for(auto cause:{"recall","expired","replacement","load","disabled",""})if(tttd::action::explodes(cause))return 2;
 if(tttd::detonationDamage(160,300)!=230||tttd::detonationDamage(320,700)!=510||tttd::detonationDamage(NAN,100)!=0)return 3;
 if(tttd::action::recovery(450,500,.2f)!=50||tttd::action::recovery(100,500,.2f)!=100||tttd::action::recovery(500,500,.2f)!=0||tttd::action::recovery(0,500,.2f)!=0||tttd::action::recovery(NAN,500,.2f)!=0)return 4;
 for(unsigned k=0;k<4;++k){tttd::summon::State s;s.sync(15);if(s.refundOne(k)||s.available(k)!=tttd::summon::maximum[k])return 5;auto a=s.reserve(k),b=s.reserve(k);if(!a||!b)return 6;const auto before=s.available(k);if(!s.refundOne(k)||s.available(k)!=before+1||!s.refundOne(k)||s.available(k)!=tttd::summon::maximum[k]||s.refundOne(k))return 7;}
 using namespace tttd::summon;
 State q;q.sync(15);
 for(unsigned i=0;i<5;++i)q.reserve(0);
 q.reserve(1);q.reserve(1);
 for(unsigned i=1;i<=3;++i){
  q.tick(17.75f);if(q.available(0)!=i-1)return 9;
  q.tick(.25f);if(q.available(0)!=i)return 10;
 }
 q.tick(7);q.reserve(0);q.reserve(0);
 if(q.available(0)!=1||q.remaining[0][q.head(0)]!=11)return 11;
 auto ticket=q.reserve(0);if(!ticket||q.available(0))return 12;
 q.refund(0,*ticket);q.tick(6.5f);
 if(q.available(0)!=1||q.available(1)!=1)return 13;
 q.tick(4.5f);if(q.available(0)!=2)return 14;
 q.tick(25);if(q.available(0)!=3||!q.refundOne(0)||q.available(0)!=4)return 15;
 q.tick(11);if(q.available(0)!=5)return 16;
 State old;old.sync(15);old.remaining[0]={0,45,46,47,48};
 if(!old.valid(true)||old.valid())return 17;
 old.migrateParallel();if(!old.valid()||old.available(0)!=1)return 18;
 old.tick(9);if(old.available(0)!=2)return 19;
 for(unsigned k=0;k<4;++k){
  State s;s.sync(15);while(s.reserve(k)){}
  s.tick(fullTime[k]-.25f);if(s.available(k)!=maximum[k]-1)return 20;
  s.tick(.25f);if(s.available(k)!=maximum[k])return 21;
 }
 tttd::summon::State locked;if(locked.refundOne(0)||locked.refundOne(4))return 8;
 std::cout<<"PASS explicit explosion causes only, current attack/max-HP arithmetic, finite capped redeploy recovery without resurrection, one-charge refund and full/locked overflow rejection for all four kinds\n";
}
