cmake_minimum_required(VERSION 3.16)
project(PracticalPINViz)

find_package(Geant4 REQUIRED ui_all vis_all)
include(${Geant4_USE_FILE})

include_directories(${PROJECT_SOURCE_DIR}/../materials)

add_executable(PracticalPINViz
  PracticalPINViz.cc
  ${PROJECT_SOURCE_DIR}/../materials/HexaborideMaterials.cc)

target_link_libraries(PracticalPINViz ${Geant4_LIBRARIES})
