#pragma once
#include <cstdint>
namespace tttd::wrench {
inline constexpr std::uint32_t resupplyCost=5000;
// Ownership is deliberately not an input: every paid request grants one wrench.
inline bool canResupply(bool firstGrantComplete,std::uint32_t gold){return firstGrantComplete&&gold>=resupplyCost;}
}
