#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
D=$HOME/HexaborideStudy_iontest; rm -rf $D; mkdir -p $D
cp -r $HOME/HexaborideStudy/materials $D/materials
mkdir -p $D/NeutronCapture; cd $HOME/HexaborideStudy/NeutronCapture
cp -r CMakeLists.txt NeutronCapture.cc src include macros $D/NeutronCapture/
cd $D/NeutronCapture
python3 $HOME/.claude-science-scratch/patch_iontest.py
mkdir -p build && cd build && cmake .. > cmake.log 2>&1 && make -j4 > make.log 2>&1; echo "BUILD rc=$?" > build.status; tail -n 3 make.log >> build.status
