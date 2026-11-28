#pragma once
#include <array>
#include <cstdint>
#include <string_view>
namespace tttd {
enum class TurretKind:std::uint8_t {Rapid,Heavy,LongRange,Howitzer};
inline constexpr float mortarMinimumRange=480.f;
enum class Trajectory:std::uint8_t {Direct,HighArc};
struct TurretProfile {
 TurretKind kind;std::string_view name;Trajectory trajectory;
 float range,baseDamage,shotsPerSecond,spinSpeed,spinToFire,recoil;
 float projectileSpeed,explosionRadius;
 std::uint32_t spellLocalID;std::string_view modelPath;
 bool ready; // A prototype profile is not an implemented in-game weapon.
};
inline constexpr std::array<TurretProfile,4> profiles{{
 {TurretKind::Rapid,"Rapid",Trajectory::Direct,2200,10,6,28,15,2,25000,0,0x807,"TTTD/Towers/TTTD_Rapid.nif",true},
 {TurretKind::Heavy,"Heavy",Trajectory::Direct,900,18,4.f,0,0,5,18000,0,0x811,"TTTD/Towers/TTTD_Heavy.nif",true},
 {TurretKind::LongRange,"LongRange",Trajectory::Direct,3300,19.8f,1.f,0,0,4,40000,0,0x812,"TTTD/Towers/TTTD_LongRange.nif",true},
 {TurretKind::Howitzer,"Mortar",Trajectory::HighArc,2640,20,.8f,0,0,0,2200,180,0x813,"TTTD/Towers/TTTD_Howitzer.nif",true}
}};
constexpr const TurretProfile& profile(TurretKind kind){return profiles[static_cast<std::size_t>(kind)];}
}

