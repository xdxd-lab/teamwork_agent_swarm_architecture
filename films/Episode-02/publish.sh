#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work/review
input="work/encoded/${1:-master}.mp4"
test -s "$input" && test -s Sound/Master.m4a || exit 1
sources=(-nostdin -v error -y -i "$input" -i Sound/Master.m4a -f ffmetadata -i chapters.ffmeta -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -metadata:s:a:0 language=zho -metadata:s:v:0 language=zho)
ffmpeg "${sources[@]}" -c copy -movflags +faststart work/review/ep2-2k.mp4
ffmpeg "${sources[@]}" -vf "scale=1920:1080:flags=lanczos+accurate_rnd" -c:v libx264 -pix_fmt yuv420p -profile:v high -level:v 4.1 -g 60 -threads 10 -crf 16 -preset medium -tag:v avc1 -maxrate 14M -bufsize 28M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart work/review/ep2-hd.mp4
mv work/review/ep2-2k.mp4 Teamwork-02-2K.mp4
mv work/review/ep2-hd.mp4 Teamwork-02.mp4
bash preview.sh
