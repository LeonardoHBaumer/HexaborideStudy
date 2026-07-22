cmake_minimum_required(VERSION 3.16)
project(ScintillationStudy)

find_package(Geant4 REQUIRED ui_all vis_all)
include(${Geant4_USE_FILE})

include_directories(${PROJECT_SOURCE_DIR}/include
                     ${PROJECT_SOURCE_DIR}/materials)

file(GLOB sources ${PROJECT_SOURCE_DIR}/src/*.cc)
file(GLOB headers ${PROJECT_SOURCE_DIR}/include/*.hh)

add_executable(ScintillationStudy ScintillationStudy.cc ${sources}
               ${PROJECT_SOURCE_DIR}/materials/ScintillatorMaterials.cc)

target_link_libraries(ScintillationStudy ${Geant4_LIBRARIES})
