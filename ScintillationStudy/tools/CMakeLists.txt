cmake_minimum_required(VERSION 3.16)
project(AttenuationCalc)

find_package(Geant4 REQUIRED)
include(${Geant4_USE_FILE})

include_directories(${PROJECT_SOURCE_DIR}/../materials)

add_executable(AttenuationCalc
  AttenuationCalc.cc
  ${PROJECT_SOURCE_DIR}/../materials/ScintillatorMaterials.cc)

target_link_libraries(AttenuationCalc ${Geant4_LIBRARIES})
