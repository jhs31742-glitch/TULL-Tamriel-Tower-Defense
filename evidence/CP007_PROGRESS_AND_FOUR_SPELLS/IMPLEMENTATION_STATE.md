# CP007 current implementation state / 2026-11-19

**LATEST USER APPROVAL:** explicit "B안으로 진행" approves concept B in WRENCH_2D_APPROVAL_ABC.png. Additional instruction: wrench must be OneHandMace / OneHanded / WeapTypeMace. B modeling resumed as build_wrench_B.py -> DW_Wrench_B.blend, new flat tool grip/ring and compact adjustable jaws; R0/R1 remain rejected. Game NIF/WEAP/input integration still pending. WRENCH_APPROVAL_GATE.md records exact scope.

## User requirements
SPEC_KO.md is current. Level points cap50; initial1 turret/30s; capacity upgrades to2/3. Shared management/buff/lifetime upgrades and four separate tower combat upgrades. Skill SUM common gates with individual skill/perk requirements. Elemental infusion CANCELLED. Harmless vanilla installation projectiles. Exact ESP filename and existing DEV mod folder retained.
Latest: common tab wrench image grants once per character; Rapid blueprint click grants its spell free once and opens its upgrade list. Other locked tower blueprints show unlock requirements/cost, then swap to actual model image and open upgrades. Wrench/rapid claim flags separate, co-save stored. No normal redelivery feature.

## Implemented source (NOT DEPLOYED)
- progression.hpp: engine-independent state (112 bytes), high-water earned points cap50, spent ledger validation, independent claim flags, shared6 ranked upgrades plus per-type4x4 ranks, unlocks3+overdrive1 (26 offers). Native rank/ownership/skill/perk/material checks, invalid state guards. Common capacity1/2/3 and base lifetime30+5/rank; per-type lifetime+3/rank. Offer prices/requirements remain provisional balance.
- plugin.cpp: uses progressed profiles for firing/scan and lifetime/capacity for deployment. Locked installation rejected. Lowest life/oldest active tower evicted at progressed capacity. SKSE serialization record type0x47525454/version1 contains112-byte State +float power remaining (116 bytes); unique ID0x44545454. No pre-CP007 released co-save schema exists. Save/load/revert callbacks; corrupted state rejected. Version4 Papyrus API, DLL0.4.0.
- progression_panel.inl: Prisma V1 separate paused/focused panel, bounded tokens main-thread queued with epoch/visibility guard; native snapshot, validated material transactions with partial-consumption rollback; once-only separate claim:wrench/claim:rapid; buy commands; new OpenPanel/BuffAll bindings. Wrench claim safely refuses until830 weapon exists. Overdrive claim requires834 spell exists. No input hooking for wrench yet.
- Overdrive buff kernel overwrite/lifetime refresh, fixed global cooldown60 persisted. Slot buff tick scales projectile power. Wrench Buff kernel exists, weapon swing detection NOT IMPLEMENTED. No buff visual yet.
- CMake DEV_FEATURES defaultON; public OFF removes native debug handlers, keeps rejection branch. Debug material100 each, temporary spell test mask, recall, buff/cooldown reset. Temporary test mask not saved. Do not mistake debug test ownership for real purchased ownership.
- Runtime Query/Load share exact SE1.5.97/AE1.6.1170 policy; compile dual SE+AE. Other AE and VR unverified.
- profiles updated to user ratio baseline10/14/11/5 damage,6/4.2/3.6/3Hz,2200/2200/3300/2640 range. Mortar recoil0.
- limitedLob45..60deg, computed speed, SDK velocity adapter are written/tested math, but plugin.cpp STILL fires old highArc. MUST wire limitedLob + per-projectile speed and nonhoming/muzzle-origin checks before mortar release.

## UI and art
assets/Data/PrismaUI/views/TTTD/panel.{html,css,js}, panel-points.css, panel-claims.css, panel-preview.js. Explicit ?preview=1 fixture only. No fallback mock in game. 4 actual NIF PNG renders,4 actual NIF feature-edge SVG blueprints. Native schema version4. Default preview now fresh unclaimed state (Lv43, smith60/enchant45 sample), initial cap1/life30.
Browser verified: initial Rapid blueprint with locked list -> free claim -> actual PNG+four upgrades, points unchanged43. Heavy blueprint click -> points43->42, Dwemer32->29, steel44->40, gear12->10; actual image+upgrade list. Common wrench image claim -> disabled one-time complete state. Prior debug/material and upgrade sample flows also checked. These are browser fixtures, NOT Skyrim inventory tests.
Evidence screenshots: PANEL_BLUEPRINT_LOCKED.jpg, PANEL_MODEL_UNLOCKED.jpg, PANEL_WRENCH_CLAIMED.jpg. Older PANEL_COMMON/TOWERS/DEBUG screenshots predate latest image-click requirement.
Wrench R0 rejected by user (toy/block-like). Archived archive/art/WRENCH_R0_REJECTED. R1 Source/Dwemer/refine_wrench_dwemer.py uses vanilla DwarvenMace textured tang with original UV, own continuous curved jaws, actual access window and exposed helical worm, small inset crystal, angular inlay. DW_Wrench_R1.blend and WRENCH_R1 views. Editable 3D proposal only, NOT weapon NIF, NOT approved by user. Do not treat old DW_Wrench.blend or build_wrench_preview.py as approved source.
Vanilla references extracted with houseCARL to VANILLA_DWEMER from stock Meshes0/1,Textures1/7. Do NOT copy PG_Output or modder replacement geometry. Vanilla textures for R1 handle referenced from stock game, other visual components generated.

## Verification / live baseline
Latest DEV and public native builds including focus-failure Hide guard both succeeded. Tests pass level point high-water/cap, initial1/30, capacity upgrades, shared/type isolation, locked/capped/invalid state, once-only claims, buff overwrite/CD, runtime policy,19 bounded lob endpoints,15 legacy arc endpoints,4200 SDK matrix cases, AV owner/scalar audio ABI. Neither SE nor AE game run performed for CP007.
LIVE remains HF2 DLL/PEX/8-record ESP + CP006 appearance. No CP007 DLL/HTML/PEX/ESP deployment. Staged four-spell ESP assets/Data and CP004/CANDIDATE is33 actual records/masterSkyrim.esm. Never copy unfinished DLL alone to live folder.

## Required next integration work
1. Continue approved B model refinement, real NIF export/weapon grip orientation/collision/first-person mesh. R1 remains rejected. Current model is a proposal only. Wrench input swing sweep first-hit consumption, power removal, per-tower wrenchCD60; independent overwrite with overdrive, buff visual.
2. HouseCARL records:830 wrench WEAP,831 panelMGEF,832 panelLesserPower,833 overdriveMGEF,834 overdriveLesserPower,835 first-personSTAT; schema reads required. Exactfull ESP filename. Connect vanilla harmless install PROJ visuals and mortar FireBall visual/explosion0 own damage.
3. Actual Papyrus signature reads, add OpenPanel/BuffAll declarations+effect scripts; controller grants only panel initially (currently still auto-grants four). Preserve old saved fields/alias cleanup. Compile via houseCARL.
4. Mortar limitedLob wiring + velocity setter, target feet, no homing, narrow elevation/slow pitch, arc raychecks.
5. Reset/restore debug spell grants on load, full inventory/save/load/input/focus tests. Actual temporary turret references not persisted, only progression/cooldown.
6. Coherent DLL/PEX/ESP/UI/assets deployment into existing H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV; verify hashes/winners; package/manifest. No new active mod folder, full ESPname. SE game QA and AE game QA separately, no compile=runtime claim.

## Supporting prior research
IMPLEMENTATION_STATE_PRE_PROGRESS.md retains reference IDs, SDK paths, exact lessons/read references and pending skills. Its planned mechanics are superseded where this file/SPEC differ. Other projects remain read-only references. No subagents or goal tools authorized.

## Approved B model checkpoint
DW_Wrench_B.blend built successfully by build_wrench_B.py. Actual front/side/rear/aerial renders in WRENCH_B; UI Wrench.png now this geometry. Read actual AERIAL and FRONT renders. Still preliminary appearance, not finalized NIF/weapon grip/collision export; no live installation. The weapon classification contract is Source/Tools/wrench_weapon_contract.json, verified OneHandMace/OneHanded/WeapTypeMace. Do not claim a WEAP record write has occurred.
