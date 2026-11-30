#!/usr/bin/env bash
# Weather / place ambience. Usage: make_ambience.sh out.wav kind duration_s   kind: wind rain snow ash night hum
set -euo pipefail
OUT=$1; K=$2; D=${3:-60}
case $K in
 wind)  F="[0]bandpass=f=700:width_type=h:w=900,tremolo=f=0.18:d=0.7,volume=1.0[a];[1]volume=0.05,vibrato=f=0.3:d=0.6[b];[a][b]amix=inputs=2:normalize=0";;
 rain)  F="[0]highpass=f=1200,lowpass=f=9000,volume=0.9[a];[1]highpass=f=3000,tremolo=f=23:d=0.9,volume=0.5[b];[a][b]amix=inputs=2:normalize=0";;
 snow)  F="[0]bandpass=f=500:width_type=h:w=700,tremolo=f=0.12:d=0.8,volume=0.8[a];[1]volume=0.03[b];[a][b]amix=inputs=2:normalize=0";;
 ash)   F="[0]bandpass=f=350:width_type=h:w=600,tremolo=f=0.1:d=0.8,volume=1.0[a];[1]highpass=f=4000,tremolo=f=9:d=1.0,volume=0.25[b];[a][b]amix=inputs=2:normalize=0";;
 night) F="[0]bandpass=f=300:width_type=h:w=500,volume=0.5[a];[1]volume=0.05,tremolo=f=15:d=1.0[b];[a][b]amix=inputs=2:normalize=0";;
 hum)   F="[0]bandpass=f=250:width_type=h:w=300,volume=0.4[a];[1]volume=0.12,tremolo=f=2.2:d=0.2[b];[a][b]amix=inputs=2:normalize=0";;
 *) echo bad kind; exit 1;;
esac
SRC1="sine=f=4300:d=$D"; [ "$K" = hum ] && SRC1="aevalsrc='0.5*sin(2*PI*120*t)+0.3*sin(2*PI*240*t)+0.15*sin(2*PI*360*t)':d=$D:s=44100"; [ "$K" = wind ] && SRC1="sine=f=620:d=$D"; [ "$K" = snow ] && SRC1="sine=f=1900:d=$D"
ffmpeg -v error -y -f lavfi -i "anoisesrc=d=$D:c=pink:a=0.5" -f lavfi -i "$SRC1" -filter_complex "$F,afade=t=in:d=2,loudnorm=I=-24:TP=-3[o]" -map "[o]" -ac 2 -ar 44100 "$OUT"
