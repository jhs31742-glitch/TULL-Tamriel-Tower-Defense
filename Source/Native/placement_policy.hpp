#pragma once
#include <array>
#include <algorithm>
#include <cstdint>
#include <string_view>
namespace tttd {
// A transient RefID is recycled across casts. Native handles include the generation.
inline constexpr std::uint64_t placementImpactKey(std::uint32_t nativeHandle,std::uint32_t projectileBase){return (std::uint64_t(projectileBase)<<32)|nativeHandle;}
struct PlacementSlot {bool live{};std::uint64_t serial{};};
struct PlacementPlan {unsigned index{};bool replacing{};};
inline PlacementPlan planPlacement(const std::array<PlacementSlot,3>& slots,unsigned capacity){
 capacity=std::clamp(capacity,1u,3u);unsigned active=0;for(auto s:slots)active+=s.live;
 if(active<capacity)for(unsigned i=0;i<3;++i)if(!slots[i].live)return {i,false};
 unsigned oldest=3;for(unsigned i=0;i<3;++i)if(slots[i].live&&(oldest==3||slots[i].serial<slots[oldest].serial))oldest=i;
 return {oldest==3?0:oldest,oldest!=3};
}
// Workshop owns a modal Prisma view. Overlay flags alone must not dismiss it.
inline bool blocksPanel(std::string_view name){
 return name=="Console"||name=="Main Menu"||name=="Loading Menu"||name=="Dialogue Menu"||name=="TweenMenu"||name=="FavoritesMenu"||name=="MagicMenu"||name=="InventoryMenu"||name=="MapMenu"||name=="Journal Menu";
}
// HUD overlays are not interactive menus. Native UI_MENU_FLAGS values are fixed by IMenu.
inline bool blocksWheel(std::string_view name,std::uint32_t flags){
 constexpr std::array<std::string_view,11> hud{"resistWidget","goldWidget","weightWidget","lvlWidget","shoutWidget","playtimeWidget","gametimeWidget","equipWidget_STB","HitMarker","BTPS Ovelay Menu","BestiaryWidget"};
 if(std::find(hud.begin(),hud.end(),name)!=hud.end())return false;
 if(name=="PrismaUI_FocusMenu"||name=="HUD Menu"||name=="Cursor Menu"||name=="Fader Menu"||name=="Overlay Menu")return false;
 if(blocksPanel(name))return true;
 constexpr std::uint32_t interactive=(1u<<0)|(1u<<2)|(1u<<16)|(1u<<3)|(1u<<4)|(1u<<5)|(1u<<13)|(1u<<17)|(1u<<24);
 // Widgets using only AlwaysOpen, RequiresUpdate, AllowSaving and render flags pass through.
 return (flags&interactive)!=0;
}
}
