#!/bin/bash
# Joins video.mp4 and mix.wav into final.mp4: loud enough for YouTube, under 20 MB.
set -e
E="-vf hqdn3d=6:5:8:8 -c:v libx264 -preset medium -b:v 2450k -maxrate 6M -bufsize 9M -pix_fmt yuv420p"
ffmpeg -y -v error -i video.mp4 -an $E -pass 1 -f null /dev/null
ffmpeg -y -v error -i video.mp4 -i mix.wav -map 0:v -map 1:a $E -pass 2 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 160k -shortest -movflags +faststart final.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 final.mp4); S=$(stat -c %s final.mp4)
echo "duration $D size $S"
python3 -c "import sys; d,s=float('$D'),int('$S'); sys.exit(0 if 25<d<59 and s<19500000 else 'FAILED: must be 25-59 s and under 19.5 MB')"
