cmake_minimum_required(VERSION 3.24)
project(TTTDNative VERSION 1.0.0 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreadedDLL")
include(Dependencies.cmake)
add_library(TTTDNative SHARED plugin.cpp)
option(TTTD_DEVELOPER_FEATURES "Keep developer implementation compiled" OFF)
option(TTTD_DEVELOPER_UI "Author release switch: expose developer tools (no user INI)" OFF)
option(TTTD_DETAILED_DIAGNOSTICS "Trace every shot; independent of developer UI" OFF)
target_compile_definitions(TTTDNative PRIVATE TTTD_DETAILED_DIAGNOSTICS=$<BOOL:${TTTD_DETAILED_DIAGNOSTICS}>)
target_compile_definitions(TTTDNative PRIVATE TTTD_DEVELOPER_UI=$<BOOL:${TTTD_DEVELOPER_UI}>)

target_compile_definitions(TTTDNative PRIVATE TTTD_DEVELOPER_FEATURES=$<BOOL:${TTTD_DEVELOPER_FEATURES}>)
target_include_directories(TTTDNative PRIVATE "${SDK}/include" "${SDK}/openvr" "${DEPS}/include")
target_compile_definitions(TTTDNative PRIVATE ENABLE_SKYRIM_SE=1 ENABLE_SKYRIM_AE=1 HAS_SKYRIM_MULTI_TARGETING=1 SPDLOG_COMPILED_LIB SPDLOG_FMT_EXTERNAL WIN32_LEAN_AND_MEAN NOMINMAX UNICODE _UNICODE)
target_compile_options(TTTDNative PRIVATE /Zc:preprocessor /permissive- /EHsc /bigobj /utf-8 /wd4996)
target_precompile_headers(TTTDNative PRIVATE "${SDK}/include/SKSE/Impl/PCH.h")
target_link_libraries(TTTDNative PRIVATE CommonLibSSE spdlog fmt version bcrypt d3d11 d3dcompiler dxgi dbghelp)
target_link_options(TTTDNative PRIVATE /MAP)
add_executable(TTTDMathTests math_tests.cpp)
target_include_directories(TTTDMathTests PRIVATE "${SDK}/include" "${SDK}/openvr" "${DEPS}/include")
target_compile_definitions(TTTDMathTests PRIVATE ENABLE_SKYRIM_SE=1 ENABLE_SKYRIM_AE=1 HAS_SKYRIM_MULTI_TARGETING=1 SPDLOG_COMPILED_LIB SPDLOG_FMT_EXTERNAL WIN32_LEAN_AND_MEAN NOMINMAX)
target_compile_options(TTTDMathTests PRIVATE /Zc:preprocessor /permissive- /EHsc /bigobj /utf-8 /wd4996)
target_precompile_headers(TTTDMathTests PRIVATE "${SDK}/include/SKSE/Impl/PCH.h")
target_link_libraries(TTTDMathTests PRIVATE CommonLibSSE spdlog fmt version bcrypt d3d11 d3dcompiler dxgi dbghelp)
enable_testing()
add_test(NAME ArticulationAndDamage COMMAND TTTDMathTests)


add_executable(TTTDSettingsTests settings_io_tests.cpp)
target_compile_options(TTTDSettingsTests PRIVATE /utf-8)
add_test(NAME SettingsRoundtrip COMMAND TTTDSettingsTests)
add_executable(TTTDEconomyTests economy_tests.cpp)
target_compile_options(TTTDEconomyTests PRIVATE /utf-8)
add_test(NAME ConfirmedEconomy57Stages COMMAND TTTDEconomyTests)
add_executable(TTTDHologramTests hologram_tests.cpp)
target_compile_options(TTTDHologramTests PRIVATE /utf-8)
add_test(NAME HologramLayoutAndBaseRepair COMMAND TTTDHologramTests "${CMAKE_CURRENT_SOURCE_DIR}/../../SF18/fixtures/USER_FORMATION.json" "${CMAKE_CURRENT_SOURCE_DIR}/../../SF18/fixtures/TTTD_Hologram_Layout.json")


add_executable(TTTDBalanceExport ../Tools/export_balance.cpp)
target_compile_options(TTTDBalanceExport PRIVATE /utf-8)


add_executable(TTTDFlameVisualTests flame_visual_tests.cpp)
target_compile_options(TTTDFlameVisualTests PRIVATE /UNDEBUG)
add_test(NAME FGFlameMotionAndBounds COMMAND TTTDFlameVisualTests)

add_executable(TTTDChargeTests charge_tests.cpp)
add_test(NAME SequentialSummonCharges COMMAND TTTDChargeTests)

add_executable(TTTDPlacementTests placement_tests.cpp)
target_compile_options(TTTDPlacementTests PRIVATE /utf-8)
add_test(NAME PlacementAndRedeploymentLimits COMMAND TTTDPlacementTests)

add_executable(TTTDHudSettingsTests hud_settings_tests.cpp)
target_compile_options(TTTDHudSettingsTests PRIVATE /utf-8)
add_test(NAME HudVisibilityAndSaveSettings COMMAND TTTDHudSettingsTests "${CMAKE_CURRENT_BINARY_DIR}/HUD_PACKET.json")

add_executable(TTTDActionTests action_tests.cpp)
target_compile_options(TTTDActionTests PRIVATE /utf-8)
add_test(NAME DetonationRedeployRecallPolicy COMMAND TTTDActionTests)
add_executable(TTTDRuntimeBudgetTests runtime_budget_tests.cpp)
target_compile_options(TTTDRuntimeBudgetTests PRIVATE /utf-8)
add_test(NAME RuntimeWorkBudgets COMMAND TTTDRuntimeBudgetTests)
add_executable(TTTDCombatPolicyTests combat_policy_tests.cpp)
add_test(NAME DragonTrackingAndCharge COMMAND TTTDCombatPolicyTests)

add_executable(TTTDLocaleTests localization_tests.cpp)
target_compile_options(TTTDLocaleTests PRIVATE /utf-8)
add_test(NAME BilingualNativePayloads COMMAND TTTDLocaleTests "${CMAKE_CURRENT_BINARY_DIR}/NATIVE_PAYLOADS.json")

add_executable(TTTDBlastVisualTests blast_visual_tests.cpp)
target_compile_options(TTTDBlastVisualTests PRIVATE /UNDEBUG /utf-8)
add_test(NAME SphericalFireBurstAndOfferCommands COMMAND TTTDBlastVisualTests)




add_executable(TTTDExpeditionTests expedition_tests.cpp)
target_compile_options(TTTDExpeditionTests PRIVATE /UNDEBUG)
add_test(NAME ExpeditionCargo COMMAND TTTDExpeditionTests)
