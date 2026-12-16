#!/bin/bash
# Three unmodified scenes from the release, with short fades only at the excerpt boundaries.
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -nostdin -v error -y -i Teamwork-02.mp4 -filter_complex '
[0:v]trim=start=6.3:end=12.8,setpts=PTS-STARTPTS,fade=t=out:st=6.34:d=0.15[v1];
[0:a]atrim=start=6.3:end=12.8,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st=6.33:d=0.15[a1];
[0:v]trim=start=52.55:end=58.7,setpts=PTS-STARTPTS,fade=t=in:d=0.15,fade=t=out:st=5.99:d=0.15[v2];
[0:a]atrim=start=52.55:end=58.7,asetpts=PTS-STARTPTS,afade=t=in:d=0.10,afade=t=out:st=5.99:d=0.15[a2];
[0:v]trim=start=135.37:end=141.1,setpts=PTS-STARTPTS,fade=t=in:d=0.12,fade=t=out:st=5.56:d=0.15[v3];
[0:a]atrim=start=135.37:end=141.1,asetpts=PTS-STARTPTS,afade=t=in:d=0.12,afade=t=out:st=5.56:d=0.15[a3];
[v1][a1][v2][a2][v3][a3]concat=n=3:v=1:a=1[v][a];[v]scale=1280:720:flags=lanczos[vout]' \
-map '[vout]' -map '[a]' -map_metadata -1 -map_chapters -1 -metadata title='PM 的新聲音｜第二集片段' -r 30 -c:v libx264 -threads 6 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart work/review/PM-cut.mp4
mv work/review/PM-cut.mp4 PM-Preview.mp4
