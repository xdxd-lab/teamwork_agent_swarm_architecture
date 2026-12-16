#!/bin/bash
set -euo pipefail
ffmpeg -v error -y -i work/master.mp4 -vf 'scale=1920:1080:flags=lanczos' -c:v libx264 -preset medium -threads 8 -crf 17 -profile:v high -level:v 4.1 -tag:v avc1 -g 60 -maxrate 13M -bufsize 22M -pix_fmt yuv420p -c:a copy -movflags +faststart work/HD.mp4
for name in Teamwork-2K Teamwork; do
  input=work/master.mp4
  if [ "$name" = Teamwork ]; then input=work/HD.mp4; fi
  ffmpeg -v error -y -i "$input" -i src/chapters.ffmeta -map 0:v:0 -map 0:a:0 -map_metadata 1 -map_chapters 1 -codec copy -movflags +faststart "work/$name-chapters.mp4"
done
for name in Teamwork-2K Teamwork; do mv "work/$name-chapters.mp4" "$name.mp4"; done
