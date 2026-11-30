#!/usr/bin/env bash
# Original dark ambient bed, different per seed. Usage: make_music.sh out.wav seed duration_seconds
set -euo pipefail
OUT=$1; SEED=${2:-1}; D=${3:-95}
ROOTS=(41.2 46.25 49.0 55.0 58.27 61.74 65.41); R=${ROOTS[$((SEED % 7))]}
RATIOS=("1.5 1.9966" "1.4142 1.8877" "1.2 1.5" "1.335 1.78" "1.5 2.0" "1.122 1.682" "1.41 1.68")
read -r A B <<<"${RATIOS[$(((SEED / 7 + SEED) % 7))]}"
F2=$(python3 -c "print($R*$A)"); F3=$(python3 -c "print($R*$B*2)")
T1=$(python3 -c "print(0.1+($SEED%5)*0.04)"); T2=$(python3 -c "print(0.12+($SEED%4)*0.05)")
ffmpeg -v error -y -f lavfi -i "sine=f=$R:d=$D" -f lavfi -i "sine=f=$F2:d=$D" -f lavfi -i "sine=f=$F3:d=$D" -f lavfi -i "anoisesrc=d=$D:c=pink:a=0.5" \
 -filter_complex "[0]volume=0.5,tremolo=f=$T1:d=0.6[a];[1]volume=0.3,tremolo=f=$T2:d=0.7[b];[2]volume=0.1,tremolo=f=0.27:d=0.8[c];[3]lowpass=f=520,highpass=f=60,volume=0.35,tremolo=f=0.12:d=0.5[n];[a][b][c][n]amix=inputs=4:normalize=0,lowpass=f=950,aecho=0.8:0.7:700|1100:0.4|0.3,afade=t=in:d=3,afade=t=out:st=$((D-4)):d=4,loudnorm=I=-26:TP=-3[o]" -map "[o]" -ac 2 -ar 44100 "$OUT"
