#include "placement_limits.hpp"
#include "redeploy_formation.hpp"
#include <iostream>
#include <limits>
int main(){using namespace tttd::placementLimits;
 if(spacingAllowed(0,0)||spacingAllowed(83.99f,0)||!spacingAllowed(84,0)||!spacingAllowed(0,-84)||!spacingAllowed(100,0)||spacingAllowed(NAN,0))return 1;
 if(!slopeAllowed(std::cos(47.f*3.14159265f/180))||slopeAllowed(std::cos(51.f*3.14159265f/180))||slopeAllowed(NAN)||slopeAllowed(-1))return 2;
 // Every formation at every retry radius still exceeds the placement spacing.
 for(unsigned count=1;count<=3;++count)for(float radius:redeployRadii){auto f=tttd::redeployFormation(count,radius);for(unsigned i=0;i<count;++i){if(std::hypot(f[i].right,f[i].forward)<radius-.01f)return 3;for(unsigned j=i+1;j<count;++j)if(!spacingAllowed(f[i].right-f[j].right,f[i].forward-f[j].forward))return 4;}}
 if(maximumHeightDifference!=120||maximumFootStep!=24||actorClearance!=50)return 5;
 std::cout<<"PASS placement spacing boundary/invalid guards, 47-degree acceptance and 51-degree rejection, all redeployment formation clearances; world collision remains runtime QA\n";
}
