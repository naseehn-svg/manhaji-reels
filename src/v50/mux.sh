#!/bin/bash
# usage: mux.sh <audioDir> <ext> <out.mp4>
set -e; D=$1; E=$2; OUT=$3; mkdir -p seg; : > seg/list.txt
node -e 'const t=require("./timeline.json");for(const s of t.scenes)console.log(s.id,t.lead,s.dur)' | while read id lead dur; do
  ffmpeg -nostdin -v error -y -i $D/$id.$E -af "adelay=$(python3 -c "print(int($lead*1000))"):all=1,apad,atrim=0:$dur,loudnorm=I=-16:TP=-1.5" -ar 48000 -ac 2 seg/$id.wav
  echo "file '$id.wav'" >> seg/list.txt
done
ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -c copy seg/all.wav
ffmpeg -v error -y -framerate 30 -i frames/%05d.jpg -i seg/all.wav -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest "$OUT"
