#!/bin/bash
# piece.sh <f0> <f1>: frames f0..f1-1 without words, near-lossless, into build/pieces. a finished piece is skipped
cd "$(dirname "$0")"; mkdir -p ../build/pieces; o=../build/pieces/$(printf %05d $1); [ -f $o.mp4 ] && exit 0; set -o pipefail
../build/film 1920 1080 $1 $2 1 | ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i pipe:0 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p" -c:v libx264 -preset veryfast -crf 12 -x264-params keyint=60:aq-mode=3 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv $o.tmp.mp4 && mv $o.tmp.mp4 $o.mp4 && echo "$1-$2 ok"
