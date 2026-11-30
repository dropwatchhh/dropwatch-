#!/usr/bin/env bash
# v2 dark ambient bed that is AUDIBLE ON PHONES: energy mostly 150 Hz - 3 kHz (minor pad, glass tone, breathy air), little sub-bass.
# Usage: make_music2.sh out.wav seed duration_s
set -euo pipefail
OUT=$1; SEED=${2:-1}; D=${3:-60}
ROOTS=(220.0 233.08 246.94 261.63 277.18 293.66 311.13); R=${ROOTS[$((SEED % 7))]}
M3=$(python3 -c "print(round($R*1.189,2))"); P5=$(python3 -c "print(round($R*1.498,2))"); O=$(python3 -c "print(round($R*2,2))"); G=$(python3 -c "print(round($R*4,2))"); H3=$(python3 -c "print(round($R*3,2))")
T1=$(python3 -c "print(0.1+($SEED%5)*0.03)"); T2=$(python3 -c "print(0.11+($SEED%4)*0.04)")
ffmpeg -v error -y \
 -f lavfi -i "sine=f=$R:d=$D" -f lavfi -i "sine=f=$(python3 -c "print($R+0.6)"):d=$D" -f lavfi -i "sine=f=$M3:d=$D" -f lavfi -i "sine=f=$P5:d=$D" -f lavfi -i "sine=f=$O:d=$D" \
 -f lavfi -i "sine=f=$G:d=$D" -f lavfi -i "anoisesrc=d=$D:c=pink:a=0.5" -f lavfi -i "sine=f=$H3:d=$D" \
 -filter_complex "[0]volume=0.5,tremolo=f=$T1:d=0.5[a];[1]volume=0.4,tremolo=f=$T2:d=0.6[b];[2]volume=0.35,tremolo=f=0.13:d=0.7[c];[3]volume=0.3,tremolo=f=0.17:d=0.7[d];[4]volume=0.22,tremolo=f=0.1:d=0.6[e];[5]volume=0.1,tremolo=f=0.15:d=0.9[g];[6]bandpass=f=1200:width_type=h:w=2400,volume=0.25,tremolo=f=0.11:d=0.6[n];[7]volume=0.2,tremolo=f=0.14:d=0.6[s];[a][b][c][d][e][g][n][s]amix=inputs=8:normalize=0,lowpass=f=4200,aecho=0.8:0.85:90|210|430:0.35|0.25|0.15,afade=t=in:d=2.5,afade=t=out:st=$(python3 -c "print(max(0,$D-3))"):d=3,loudnorm=I=-22:TP=-3[o]" -map "[o]" -ac 2 -ar 44100 "$OUT"
