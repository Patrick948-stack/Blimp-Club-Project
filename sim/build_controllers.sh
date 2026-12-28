#!/bin/sh
# Compile the club controller exactly as supplied, plus the Rev D proposal, into host libraries.
# The project headers are found through -iquote-style order: shim first, so IMU.h needs no Adafruit code.
set -e
cd "$(dirname "$0")"; mkdir -p build
# Handoff package: club code is in reference/firmware/src. Club repository: it is in src.
F=../reference/firmware/src; [ -d "$F" ] || F=../src; P=../firmware_proposal
one() { # name srcdir extra-flags
  n=$1; d=$2; shift 2
  rm -rf "build/$n.src"; mkdir "build/$n.src"
  cp "$d/StateMachine.cpp" "$d/StateMachine.h" "build/$n.src/"
  cp "$F/motor.h" "build/$n.src/Motor.h"; cp "$F/Vision.h" "build/$n.src/"
  cp "$F/motor.cpp" "build/$n.src/motor.cpp"
  ${CXX:-c++} -std=c++17 -O2 -shared -fPIC -w -Ishim "-Ibuild/$n.src" "$@" shim/bridge.cpp "build/$n.src/StateMachine.cpp" "build/$n.src/motor.cpp" -o "build/$n.so"
}
one delivered $F
# Ablation: only the pitch sign and vertical scale are corrected; every gain stays as delivered.
one pitch_fix_only $P -DV_DIV=MAX_H -DKD_VALUE=5 -DTKD_VALUE=5 -DFWD_VALUE=40 -DUPWARD_VALUE=20 -DTURN_CAP_VALUE=255 -DTURN_BASE_VALUE=40 -DDB_VALUE=0.314159 -DCOMMIT_MS_VALUE=0
# Ablation: everything except the commit phase.
one no_commit $P -DV_DIV=MAX_H -DCOMMIT_MS_VALUE=0
# V_DIV=MAX_H stands for one more change, in blimp.ino: VERTICAL_DEG_PER_PIXEL = VERTICAL_FOV_DEG / MAX_H.
one proposed $P -DV_DIV=MAX_H
# Your own experiment, called "mine": copy firmware_proposal to my_firmware and edit the copy, or pass flags such as -DCOMMIT_MS_VALUE=1000.
# Editing firmware_proposal itself would change "proposed" too, and then there is nothing left to compare with.
M=$P; [ -d ../my_firmware ] && M=../my_firmware
if [ $# -gt 0 ] || [ "$M" != "$P" ]; then one mine $M -DV_DIV=MAX_H "$@"; fi
one proposed_fig8 $P -DV_DIV=MAX_H -DCOURSE_FIGURE8
