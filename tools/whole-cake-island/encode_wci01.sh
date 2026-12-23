#!/usr/bin/env bash
# AV1 (SVT, 10-bit 1080p, constant quality) + Opus. CRF 26-38 were indistinguishable from the source by eye
# (SSIM .9950-.9926); 36 is the small end with a little margin. Encoded in parallel pieces that meet on shot changes.
set -euo pipefail
cd /home/user/work/wci; OUT=CanonPiece_Whole_Cake_Island_01_English_Subbed_V2.mp4
piece() { # name, first frame, end frame
  ffmpeg -hide_banner -v error -stats -y -ss "$(python3 -c "print(max(0,($2-.5)*1001/24000))")" -i master.mkv -frames:v $(($3-$2)) \
    -vf "setpts=N*1001/24000/TB,format=yuv420p10le" -r 24000/1001 -c:v libsvtav1 -preset 5 -crf "${CRF:-36}" -g 240 -svtav1-params tune=0 \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv "$1.ivf" 2> "$1.log"
}
pids=(); piece v0 0 3956 & pids+=($!); piece v1 3956 9872 & pids+=($!); piece v2 9872 14328 & pids+=($!); piece v3 14328 16549 & pids+=($!)
for p in "${pids[@]}"; do wait "$p"; done
printf "file '%s'\n" v0.ivf v1.ivf v2.ivf v3.ivf > v.txt
# +1.3 dB toward the other releases' loudness, peak-limited with its delay compensated
ffmpeg -v error -y -r 24000/1001 -f concat -i v.txt -i master.wav -map 0:v -map 1:a -c:v copy -af "volume=1.3dB,alimiter=limit=0.84:level=0:latency=1" \
  -c:a libopus -b:a 96k -movflags +faststart -metadata title="CanonPiece — Whole Cake Island 01 (English Subbed)" "$OUT"
ls -l "$OUT"
