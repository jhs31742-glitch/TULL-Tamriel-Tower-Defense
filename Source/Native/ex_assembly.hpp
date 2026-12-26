#pragma once
namespace assembly24 {
struct Pose { float x,y,z,angle,scale,alpha; };
inline float ease(float v){
 v=std::clamp(v,0.f,1.f);
 return v*v*(3.f-2.f*v);
}
inline int sector(float x){return std::clamp(int((x+2200.f)*24.f/4400.f),0,23);}
inline float reveal(int j){return .095f+.044f*std::abs(float(j)-11.5f);}
inline Pose dust(int i,float d,float altitude){
 if(i>=48){
  float a=ease((d+.76f)/.63f)*(1-ease((d-.36f)/1.45f));
  return {0,0,1810-altitude-d*(230+40.f*(i-48)),d*(.31f+.07f*(i-48)),1,.67f*a};
 }
 const int j=i/2;
 const float q=d-reveal(j), seed=float(i)*2.399963f;
 const float drift=1-ease((q+.83f+.09f*(i%2))/.87f);
 const float release=ease(q/.93f);
 const float angle=seed+.91f*drift;
 const float r=(1790+485*std::sin(seed*3))*drift+release*510;
 const float a=ease((q+.91f)/.56f)*(1-ease((q-.06f)/(.52f+.20f*(i%2))));
 return {(j-11.5f)*(4400.f/24)*(1-drift)+r*std::cos(angle),r*std::sin(angle),
         drift*(1740-altitude+245*std::cos(seed))-release*380,
         1.3f*std::sin(seed)*drift+.34f*release,1-.33f*drift+.35f*release,a};
}
}
