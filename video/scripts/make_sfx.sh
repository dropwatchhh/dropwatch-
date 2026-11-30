#!/usr/bin/env bash
# Original sound effects, synthesised with ffmpeg (no third-party audio). Output: remotion/public/sfx/*.wav
set -euo pipefail
cd "$(dirname "$0")/.."; O=remotion/public/sfx; mkdir -p $O
g(){ ffmpeg -v error -y "${@:2}" -ac 2 -ar 44100 "$O/$1.wav"; }
g knock      -f lavfi -i "aevalsrc='0.9*sin(2*PI*85*t)*exp(-26*mod(t,0.55))*lt(t,1.65)+0.3*(random(0)*2-1)*exp(-90*mod(t,0.55))*lt(t,1.65)':d=1.9:s=44100" -af "lowpass=f=700,alimiter=limit=0.9"
g door_slam  -f lavfi -i "aevalsrc='(0.9*sin(2*PI*58*t)+0.7*(random(0)*2-1))*exp(-9*t)':d=1.4:s=44100" -af "lowpass=f=500,aecho=0.7:0.6:90:0.4,alimiter=limit=0.9"
g heartbeat  -f lavfi -i "aevalsrc='0.9*sin(2*PI*52*t)*(exp(-22*mod(t,0.95))+0.7*exp(-22*mod(t+0.73,0.95)))':d=3.8:s=44100" -af "lowpass=f=160,alimiter=limit=0.9"
g whoosh     -f lavfi -i "anoisesrc=d=1.4:c=pink:a=0.6" -af "highpass=f=250,lowpass=f=4000,afade=t=in:d=0.7,afade=t=out:st=0.7:d=0.7"
g riser      -f lavfi -i "aevalsrc='(0.35*sin(2*PI*(70*t+45*t*t))+0.25*(random(0)*2-1))*pow(t/3.2,2)':d=3.2:s=44100" -af "lowpass=f=2600,afade=t=out:st=3.0:d=0.2"
g sting      -f lavfi -i "aevalsrc='(0.35*sin(2*PI*440*t)+0.3*sin(2*PI*466*t)+0.3*sin(2*PI*622*t)+0.5*sin(2*PI*55*t))*exp(-2.2*t)':d=2.6:s=44100" -af "alimiter=limit=0.9"
g static     -f lavfi -i "anoisesrc=d=1.8:c=white:a=0.5" -af "bandpass=f=1800:width_type=h:w=2500,tremolo=f=13:d=0.5,afade=t=out:st=1.4:d=0.4"
g bell       -f lavfi -i "aevalsrc='0.4*(sin(2*PI*220*t)+0.6*sin(2*PI*607*t)+0.4*sin(2*PI*1188*t)+0.25*sin(2*PI*1958*t))*exp(-1.3*t)':d=4.5:s=44100" -af "aecho=0.6:0.5:250:0.35,alimiter=limit=0.9"
g creak      -f lavfi -i "aevalsrc='0.5*sin(2*PI*150*t+5*sin(2*PI*4.5*t))*(0.5+0.5*sin(2*PI*1.3*t))':d=2.2:s=44100" -af "lowpass=f=1200,afade=t=in:d=0.3,afade=t=out:st=1.6:d=0.6"
g growl      -f lavfi -i "aevalsrc='0.7*sin(2*PI*46*t+7*sin(2*PI*24*t))+0.3*(random(0)*2-1)':d=2.4:s=44100" -af "lowpass=f=320,afade=t=in:d=0.4,afade=t=out:st=1.7:d=0.7,alimiter=limit=0.9"
g wind       -f lavfi -i "anoisesrc=d=4.5:c=pink:a=0.5" -af "lowpass=f=700,tremolo=f=0.4:d=0.6,afade=t=in:d=1,afade=t=out:st=3.3:d=1.2"
g whisper    -f lavfi -i "anoisesrc=d=2.2:c=white:a=0.4" -af "bandpass=f=4200:width_type=h:w=3000,tremolo=f=6:d=0.9,afade=t=in:d=0.3,afade=t=out:st=1.6:d=0.6"
ls $O
