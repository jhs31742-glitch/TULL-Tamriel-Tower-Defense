cmake_minimum_required(VERSION 3.24)
project(TTTD_ParticleAudit LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
add_executable(particle_audit particle_detail.cpp)
target_include_directories(particle_audit PRIVATE G:/SkyrimDev/BasicAttackMagic/parallel/S03_NIF_ASSEMBLY/generator/vendor/nifly/include G:/SkyrimDev/BasicAttackMagic/parallel/S03_NIF_ASSEMBLY/generator/vendor/nifly/external/half G:/SkyrimDev/BasicAttackMagic/parallel/S03_NIF_ASSEMBLY/generator/vendor/nifly/external)
target_link_libraries(particle_audit PRIVATE G:/SkyrimDev/BasicAttackMagic/parallel/S03_NIF_ASSEMBLY/work/build/nifly/src/nifly.lib)
target_compile_options(particle_audit PRIVATE /utf-8 /EHsc)

