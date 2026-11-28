#pragma once
#include <array>
#include <cstdint>
#include <string_view>
namespace tttd {
enum class TurretKind:std::uint8_t {Rapid,Heavy,LongRange,Howitzer};
enum class Trajectory:std::uint8_t {Direct,HighArc};
struct TurretProfile {
 TurretKind kind;std::string_view name;Trajectory trajectory;
 float range,baseDamage,shotsPerSecond,spinSpeed,spinToFire,recoil;
 float projectileSpeed,explosionRadius;
 std::uint32_t spellLocalID;std::string_view modelPath;
 bool ready; // A prototype profile is not an implemented in-game weapon.
};
inline constexpr std::array<TurretProfile,4> profiles{{
 {TurretKind::Rapid,"Rapid",Trajectory::Direct,2200,9,6,28,15,2,25000,0,0x807,"TTTD/TTTD_HoverTurret.nif",true},
 {TurretKind::Heavy,"Heavy",Trajectory::Direct,2000,60,.8f,0,0,5,18000,0,0,"",false},
 {TurretKind::LongRange,"LongRange",Trajectory::Direct,5000,75,.5f,0,0,4,40000,0,0,"",false},
 {TurretKind::Howitzer,"Howitzer",Trajectory::HighArc,3500,100,.33f,0,0,7,3000,180,0,"",false}
}};
constexpr const TurretProfile& profile(TurretKind kind){return profiles[static_cast<std::size_t>(kind)];}
}
