#pragma once
#include <cstdint>
namespace tttd::forms {
// CP008 new records, allocated immediately after the existing 0x820 explosion.
inline constexpr std::uint32_t blastSpell=0x861,wrench=0x821,panelEffect=0x822,panelPower=0x823;
inline constexpr std::uint32_t boostEffect=0x824,boostPower=0x825,wrenchFirstPerson=0x826;
}
