#!/bin/bash
# joins the pieces, lays the words on top, adds the sound
cd "$(dirname "$0")/../build"; set -e -o pipefail; ls pieces/*.mp4 | grep -v tmp | sort | sed "s/^/file /" > pieces.txt
P=0; for f in $(sed 's/file //' pieces.txt); do n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $f); P=$((P+n)); done
[ "$P" = 7075 ] || { echo "expected 7075 frames, found $P"; exit 1; }
ffmpeg -nostdin -loglevel error -f concat -safe 0 -i pieces.txt -vf "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24" -f rawvideo - | ./comp 1920 1080 0 titles.bin | ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i pipe:0 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 21.5 -maxrate 22M -bufsize 44M -x264-params aq-mode=3:aq-strength=0.9:keyint=60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv video.mp4
ffmpeg -nostdin -loglevel error -y -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart -metadata title="以后再做" 以后再做_1080p.mp4; ls -la 以后再做_1080p.mp4
