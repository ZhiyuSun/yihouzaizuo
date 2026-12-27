#!/bin/bash
# ./make.sh            everything, start to finish
# ./make.sh <step>     build | assets | music | frames | final
# ./make.sh still T    one picture at second T, without words, to build/still.png
set -e; cd "$(dirname "$0")"; mkdir -p build
assets(){ (cd src; python3 ui.py; python3 glyphs.py; python3 titles.py 1 ../build/titles.bin); }
build(){ src/build.sh; }
music(){ (cd music; python3 score.py; python3 sfx.py; python3 mix.py); }
frames(){ for ((i=0;i<7075;i+=200)); do echo "$i $((i+200<7075?i+200:7075))"; done | xargs -P"${JOBS:-2}" -L1 src/piece.sh; }
final(){ src/final.sh; }
still(){ (cd src; ../build/film 1920 1080 list "$1" ../build/still); ffmpeg -nostdin -loglevel error -y -i "$(ls -t build/still_*.ppm | head -1)" build/still.png; rm -f build/still_*.ppm; echo build/still.png; }
case "${1:-all}" in all) assets; build; music; frames; final;; still) still "$2";; build|assets|music|frames|final) "$1";; *) sed -n 2,4p "$0"; exit 1;; esac
