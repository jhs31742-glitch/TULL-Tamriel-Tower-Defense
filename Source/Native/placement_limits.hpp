#pragma once
#include <array>
#include <cmath>
namespace tttd::placementLimits {
// CP077: closer placement; retain ground, wall and overhead validation.
inline constexpr float minimumSpacing=84.f,adjacentOffset=90.f;
inline constexpr float minimumNormalZ=.64278761f; // cos(50 degrees)
inline constexpr std::array<float,3> redeployRadii{120.f,160.f,200.f};
inline constexpr float maximumHeightDifference=120.f,footprintProbe=20.f,maximumFootStep=24.f,actorClearance=50.f;
inline bool spacingAllowed(float dx,float dy){return std::isfinite(dx)&&std::isfinite(dy)&&std::hypot(dx,dy)>=minimumSpacing;}
inline bool slopeAllowed(float z){return std::isfinite(z)&&z>=minimumNormalZ;}
}
