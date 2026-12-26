#include "expedition.hpp"
#include <cassert>
using namespace tttd::expedition;
int main(){
 static_assert(periods[0]==60 && periods[1]==60 && saveVersion==2);
 State old;old.route=1;old.elapsed=150;old.seed=42;old.ticks=13;old.count[13]=2;
 assert(old.restoreProgress(1)&&old.elapsed==30&&old.used()==30&&old.seed==42&&old.ticks==13);
 assert(old.restoreProgress(2)&&old.elapsed==30&&!old.advance(29)&&old.advance(1)==1);
 old.elapsed=299.9f;assert(old.restoreProgress(1)&&old.elapsed<60&&old.elapsed>59);
 old.elapsed=300;assert(!old.restoreProgress(1));old.elapsed=60;assert(!old.restoreProgress(2));
 old.route=0;old.elapsed=42;assert(old.restoreProgress(1)&&old.elapsed==42&&!old.restoreProgress(3));
 for(U r=0;r<2;++r){
  State a;a.select(r);assert(!a.advance(59)&&a.advance(1)==1&&a.advance(240)==4);
  assert(a.count[0]+a.count[1]+a.count[2]+a.count[3]==(r?5u:15u));
 }
 State s;assert(s.valid()&&!s.advance(30)&&s.elapsed==30);assert(s.advance(30)==1&&s.used()>0);
 auto n=s.used();s.advance(25);s.select(0);assert(s.elapsed==25);s.select(1);assert(!s.elapsed&&s.used()==n);
 assert(!s.advance(59)&&s.advance(1)==1);
 State t=s;assert(t.advance(600)==10);s.advance(300);s.advance(300);assert(s.count==t.count&&s.seed==t.seed);
 s.advance(9999999);assert(s.used()==capacity&&s.valid()&&s.advance(300)==0);
 auto original=s.count;s.claim([](U,U){return 0u;});assert(s.count==original);
 auto got=s.claim([](U,U x){return x;});assert(got&&!s.used()&&!s.claim([](U,U x){return x;}));assert(s.advance(300)==5);
 static_assert(capacity==1500);
 s={};s.count[0]=1000;assert(s.valid()&&s.advance(60)==1&&s.used()>1000);
 s.count={};s.count[0]=capacity;assert(s.valid()&&!s.advance(60));
 for(U r=0;r<2;++r){
  State a;a.select(r);
  U bonus[3]={};
  constexpr U samples=100000;
  for(U k=0;k<samples;++k){
   a.count={};assert(a.advance(periods[r])==1);
   U group[4]={};for(U j=0;j<14;++j)group[j/4]+=a.count[j];
   assert(group[0]==(r?1u:3u));
   for(U j=1;j<4;++j){assert(group[j]<=1);bonus[j-1]+=group[j];}
  }
  const double expected[]={r?.17:.40,r?.12:.03,r?.03:.005};
  for(U j=0;j<3;++j)assert(std::abs(double(bonus[j])/samples-expected[j])<.005);
 }
 s.count[0]=capacity+1;assert(!s.valid());s={};s.route=2;assert(!s.valid());
}