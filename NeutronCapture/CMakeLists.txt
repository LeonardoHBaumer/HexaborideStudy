cmake_minimum_required(VERSION 3.16...3.21)
project(NeutronCapture)

find_package(Geant4 REQUIRED ui_all vis_all)
include(${Geant4_USE_FILE})

# Include directories
include_directories(
  ${PROJECT_SOURCE_DIR}/include
  ${PROJECT_SOURCE_DIR}/../materials
)

# Source files
file(GLOB sources
  ${PROJECT_SOURCE_DIR}/src/*.cc
  ${PROJECT_SOURCE_DIR}/../materials/HexaborideMaterials.cc
)

file(GLOB headers
  ${PROJECT_SOURCE_DIR}/include/*.hh
  ${PROJECT_SOURCE_DIR}/../materials/HexaborideMaterials.hh
)

# Executable
add_executable(NeutronCapture NeutronCapture.cc ${sources} ${headers})
target_link_libraries(NeutronCapture ${Geant4_LIBRARIES})

# Copy macros to build directory
file(GLOB MACRO_FILES ${PROJECT_SOURCE_DIR}/macros/*.mac)
foreach(_macroFile ${MACRO_FILES})
  configure_file(${_macroFile}
    ${PROJECT_BINARY_DIR}/${_macroFile_NAME} COPYONLY)
endforeach()

# Copy output directories
file(MAKE_DIRECTORY ${PROJECT_BINARY_DIR}/output/histo)
file(MAKE_DIRECTORY ${PROJECT_BINARY_DIR}/output/ntuple)
