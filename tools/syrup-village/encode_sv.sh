#!/usr/bin/env bash
# Join the rendered segments and encode the final release to a size target (H.264 + AAC, MP4).
set -euo pipefail
cd /home/user/work/sv
TARGET_BYTES=${TARGET_BYTES:-290000000}   # 2 h 47 min: x264 overshot a 296 MB target by 2%, so aim lower
AUDIO_K=96
OUT=out/CanonPiece_Syrup_Village_English_Subbed.mp4
mkdir -p out
: > seg/list.txt
for f in seg/[0-9][0-9].mkv; do echo "file '$PWD/$f'" >> seg/list.txt; done

DUR=0
for f in seg/[0-9][0-9].mkv; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  DUR=$(awk -v a=$DUR -v b=$d 'BEGIN{printf "%.3f", a+b}')
done
# total kbit budget minus audio, minus ~0.6% container overhead
VK=$(awk -v t=$TARGET_BYTES -v d=$DUR -v a=$AUDIO_K 'BEGIN{printf "%d", (t*8/1000/d)*0.994 - a}')
echo "duration ${DUR}s  video ${VK}k  audio ${AUDIO_K}k"

X264=(-vf scale=960:540:flags=lanczos -c:v libx264 -preset slow -tune animation -profile:v high -level:v 3.1 -pix_fmt yuv420p
      -b:v ${VK}k -maxrate $((VK * 4))k -bufsize $((VK * 8))k -g 240 -keyint_min 24
      -x264-params "aq-mode=3:aq-strength=0.8")
ffmpeg -hide_banner -v error -stats -y -f concat -safe 0 -i seg/list.txt -map 0:v "${X264[@]}" -pass 1 -passlogfile seg/x264 -an -f null /dev/null
ffmpeg -hide_banner -v error -stats -y -f concat -safe 0 -i seg/list.txt -map 0:v "${X264[@]}" -pass 2 -passlogfile seg/x264 -an "$OUT"
# Audio: rebuilt from the sources so every segment is sample-locked to its video (2002 samples per frame),
# limiter with latency compensation (adds no delay). Replaces the video-only file's audio in place.
python3 rebuild_audio_sv.py
mv out/CanonPiece_Syrup_Village_English_Subbed.fixed.mp4 "$OUT"
ls -l "$OUT"
ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_name,profile,width,height,bit_rate,start_time -of compact "$OUT"
python3 verify_sv.py "$OUT"
