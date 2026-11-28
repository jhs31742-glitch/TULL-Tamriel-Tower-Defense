#pragma once
#include <REL/Version.h>
namespace tttd {
// Both loader entry points share the same audited SE + AE target policy.
constexpr bool supportsRuntime(REL::Version v){return v==REL::Version{1,5,97,0}||v==REL::Version{1,6,1170,0};}
}
