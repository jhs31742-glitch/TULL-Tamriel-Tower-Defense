#pragma once
#include <array>
#include <cstdint>
#include <string_view>
namespace tttd {
enum class TurretKind:std::uint8_t {Rapid,Heavy,LongRange,Howitzer};
inline constexpr float mortarMinimumRange=250.f;
inline constexpr float maximumRangeBonus=200.f;
enum class Trajectory:std::uint8_t {Direct,HighArc};
struct TurretProfile {
 TurretKind kind;std::string_view name;Trajectory trajectory;
 float range,baseDamage,shotsPerSecond,spinSpeed,spinToFire,recoil;
 float projectileSpeed,explosionRadius;
 std::uint32_t spellLocalID;std::string_view modelPath;
 bool ready; // A prototype profile is not an implemented in-game weapon.
};
inline constexpr std::array<TurretProfile,4> profiles{{
 {TurretKind::Rapid,"Rapid",Trajectory::Direct,700,(40.f/6.f),6,28,15,2,25000,0,0x807,"TTTD/Towers/TTTD_Rapid.nif",true},
 {TurretKind::Heavy,"Heavy",Trajectory::Direct,800,(70.f/3.f),4.f,0,0,5,18000,0,0x811,"TTTD/Towers/TTTD_Heavy.nif",true},
 {TurretKind::LongRange,"LongRange",Trajectory::Direct,1900,160,.5f,0,0,4,40000,0,0x812,"TTTD/Towers/TTTD_LongRange.nif",true},
 {TurretKind::Howitzer,"Mortar",Trajectory::HighArc,1300,100,.8f,0,0,0,2200,180,0x813,"TTTD/Towers/TTTD_Howitzer.nif",true}
}};
constexpr const TurretProfile& profile(TurretKind kind){return profiles[static_cast<std::size_t>(kind)];}
}

