#include "blast_visual_math.hpp"
#include "blast_camera.hpp"
#include "offer_command.hpp"
#include "progression.hpp"
#include <iostream>
#include <fstream>
#include <cassert>
#include <limits>
int main(int argc,char** argv){
 using namespace tttd::blastVisual;
 std::ofstream out;if(argc>1){out.open(argv[1]);out<<"[";}bool comma=false;unsigned checked=0;
 std::array<bool,frameCount> seen{};
 for(bool fleet:{false,true})for(int f=-1;f<=1000;++f){
  const float age=f/1000.f;auto s=sample(0,age,fleet);++checked;
  if(age>=0&&age<.90f){assert(s.opacity==1&&s.frame<frameCount);assert(s.x==0&&s.y==0&&s.z==0&&s.roll==0&&!s.smoke);assert(std::abs(s.width/s.height-16.f/11.f)<.00001f);seen[s.frame]=true;}
  else assert(s.opacity==0);
 }
 assert(std::all_of(seen.begin(),seen.end(),[](bool v){return v;})&&duration(false)==.90f&&duration(true)==.90f);
 assert(sample(0,.899f,false).frame==89&&sample(0,.90f,false).opacity==0);
 assert(sample(1,.1f,false).opacity==0&&sample(0,std::numeric_limits<float>::quiet_NaN(),false).opacity==0);
 assert(sample(0,.1f,true).width>sample(0,.1f,false).width);
 for(bool fleet:{false,true}){float prior=1;for(int d=0;d<2000;++d){const auto v=shakeStrength(float(d),fleet);assert(v>=0&&v<=prior);prior=v;}assert(shakeStrength(2000,fleet)==0);assert(shakeDuration(fleet)>=.4f&&shakeDuration(fleet)<=.5f);}
 assert(shakeStrength(-1,false)==0&&shakeStrength(std::numeric_limits<float>::quiet_NaN(),true)==0);
 for(bool fleet:{false,true})for(int d=0;d<1200;++d){const float old=(fleet?.90f:.65f)*std::clamp(1.f-d/(fleet?1100.f:850.f),0.f,1.f);assert(std::abs(shakeStrength(float(d),fleet)-std::min(1.f,old*2))<.00001f);}
 for(bool fleet:{false,true}){
  tttd::blastCamera::Mixer mix;mix.push(0,.6f,fleet);const auto main=mix.next(0);assert(main.strength==.6f&&std::abs(main.seconds-shakeDuration(fleet))<.00001f);
  assert(mix.next(.1).strength==0);
  const double first=shakeDuration(fleet)+.001,second=shakeDuration(fleet)+.261;
  auto a=mix.next(first),b=mix.next(second);assert(std::abs(a.strength-.252f)<.00001f&&std::abs(b.strength-.108f)<.00001f);
  assert(b.seconds>.31f&&mix.next(shakeDuration(fleet)+.581).strength==0);
  mix={};assert(mix.next(.5).strength==0); // world reset discards pending aftershocks
 }
 {tttd::blastCamera::Mixer mix;mix.push(0,.2f,true);mix.push(0,.8f,true);mix.push(0,.4f,true);assert(mix.next(0).strength==.8f);assert(mix.next(.01).strength==0);mix.push(.2,.3f,false);assert(mix.next(.2).strength==0);}
 {tttd::blastCamera::Mixer mix;mix.push(0,.6f,false);mix.next(0);mix.next(.401);mix.push(.5,.8f,false);assert(mix.next(.5).strength==.8f);assert(mix.next(.662).strength==0);}
 {tttd::blastCamera::Mixer mix;mix.push(0,.6f,true);auto late=mix.next(.95);assert(late.strength>0&&late.seconds>.1f);assert(mix.next(1.061).strength==0);}
 // Light must extinguish before the smoke tail, remain bounded and never revive.
 for(bool fleet:{false,true}){float prior=3;for(int i=0;i<=1000;++i){auto v=lightIntensity(i/1000.f,fleet);assert(v>=0&&v<=prior);prior=v;}assert(lightIntensity(.38f,fleet)==0&&lightIntensity(-1,fleet)==0);}
 assert(lightIntensity(std::numeric_limits<float>::quiet_NaN(),false)==0);
 assert(glowStrength(0)>1&&glowStrength(.45f)==1&&glowStrength(.89f)==1);
 // The exact parser used by panelCommand, against every real offer ID.
 tttd::growth::State state{};unsigned ids=0;
 for(unsigned i=0;i<tttd::growth::offerCount;++i){if(!tttd::growth::isOffer(i))continue;auto offer=tttd::growth::offer(state,i);for(auto prefix:{"buy:","info:"}){auto token=std::string(prefix)+std::string(offer.id);auto parsed=tttd::panel::parseOffer(token);assert(parsed&&parsed->id==offer.id&&parsed->information==(prefix==std::string_view("info:")));}++ids;}
 for(auto bad:{"info:","buy:","info::t0_damage","info:t0_damage:extra","info:UPPER","other:t0_damage"})assert(!tttd::panel::parseOffer(bad));
 assert(tttd::panel::informationCue(0,3)=="requirements"&&tttd::panel::informationCue(3,3)=="maximum");
 std::cout<<"PASS "<<checked<<" approved-sequence samples: all 90 frames, hard 900ms cutoff, scale, bounded shake and extinguishing light; "<<ids<<" real buy/info offer IDs and information cue selection\n";
}
