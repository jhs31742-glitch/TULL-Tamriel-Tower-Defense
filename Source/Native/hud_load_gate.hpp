#pragma once
#include <atomic>
#include <cstdint>
namespace tttd::hud {
// Menu notifications invalidate previously scheduled draws immediately.
// Only the main thread owns stableSince and observed.
struct LoadGate {
 std::atomic_uint64_t revision{1}, released{0};
 std::atomic_bool menu{false};
 std::uint64_t observed=0;
 std::int64_t stableSince=0;
 void invalidate(){revision.fetch_add(1);}
 void loading(bool open){menu.store(open);invalidate();}
 bool blocked()const{return menu.load()||released.load()!=revision.load();}
 void sample(bool usable,std::int64_t now){
  const auto token=revision.load();
  if(!usable||menu.load()){
   if(released.load()==token)invalidate();
   observed=0;return;
  }
  if(observed!=token){observed=token;stableSince=now;}
  if(now-stableSince>=300)released.store(token);
 }
};
}
