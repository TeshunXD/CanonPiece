#!/usr/bin/env bash
# Stitch an arc's parts into ONE continuous episode, ready for streaming.
#
# Usage:
#   tools/build-arc.sh [--encode] [--title-prefix "Episode"] <arc-id> part1.mkv part2.mkv ...
#
# Parts are joined in the order given. Output goes to out/<arc-id>/:
#   index.m3u8 + seg_*.ts   HLS stream (6-second segments)
#   subs.en.vtt             first subtitle track of every part, merged & re-timed
#   chapters.json           one marker per part (the "episodes" on the timeline)
#   thumbs/sheet_*.jpg      preview sprite sheets for timeline hover
#   thumbs.vtt              sprite index used by the player
#   poster.jpg              frame from ~10% in, used as card/poster art
#
# By default the video/audio is copied without re-encoding (fast, lossless) which
# works when every part is H.264 + AAC with matching settings. Pass --encode to
# re-encode to 1080p H.264/AAC if parts differ or use other codecs (HEVC, Opus…).
set -euo pipefail

ENCODE=0
PREFIX="Part"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --encode) ENCODE=1; shift ;;
    --title-prefix) PREFIX="$2"; shift 2 ;;
    *) break ;;
  esac
done
[[ $# -ge 2 ]] || { sed -n '2,20p' "$0"; exit 1; }

ARC="$1"; shift
PARTS=("$@")
OUT="out/$ARC"
mkdir -p "$OUT/thumbs"
LIST="$OUT/.concat.txt"
: > "$LIST"

echo "==> Measuring ${#PARTS[@]} part(s)"
CHAPTERS="["
OFFSET=0
for i in "${!PARTS[@]}"; do
  f="$(realpath "${PARTS[$i]}")"
  printf "file '%s'\n" "${f//\'/\'\\\'\'}" >> "$LIST"
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  name=$(basename "${PARTS[$i]}"); name="${name%.*}"
  title="$PREFIX $((i + 1))"
  [[ $i -gt 0 ]] && CHAPTERS+=","
  CHAPTERS+=$(printf '\n  {"start": %.3f, "title": "%s", "file": "%s"}' "$OFFSET" "$title" "${name//\"/}")
  OFFSET=$(awk -v a="$OFFSET" -v b="$dur" 'BEGIN{printf "%.3f", a+b}')
done
CHAPTERS+=$'\n]'
echo "$CHAPTERS" > "$OUT/chapters.json"
echo "    total length: $(awk -v s="$OFFSET" 'BEGIN{printf "%d:%02d:%02d", s/3600, (s%3600)/60, s%60}')"

echo "==> Building HLS stream"
if [[ $ENCODE -eq 1 ]]; then
  CODEC=(-c:v libx264 -preset medium -crf 20 -vf "scale=-2:'min(1080,ih)'" -pix_fmt yuv420p
         -g 144 -keyint_min 144 -sc_threshold 0 -c:a aac -b:a 160k -ac 2)
else
  CODEC=(-c:v copy -c:a aac -b:a 160k -ac 2)
fi
ffmpeg -hide_banner -loglevel warning -stats -y -f concat -safe 0 -i "$LIST" \
  -map 0:v:0 -map 0:a:0 "${CODEC[@]}" \
  -f hls -hls_time 6 -hls_playlist_type vod -hls_segment_filename "$OUT/seg_%05d.ts" "$OUT/index.m3u8"

echo "==> Extracting subtitles"
if ffprobe -v error -select_streams s:0 -show_entries stream=index -of csv=p=0 "$(realpath "${PARTS[0]}")" | grep -q .; then
  ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$LIST" -map 0:s:0 -c:s webvtt "$OUT/subs.en.vtt" \
    && echo "    wrote subs.en.vtt" || echo "    (subtitle extraction failed — image-based subs can't become VTT)"
else
  echo "    no subtitle track found"
fi

echo "==> Generating timeline preview sprites (1 frame / 10s)"
INTERVAL=10; TW=160; TH=90; COLS=10; ROWS=10
ffmpeg -hide_banner -loglevel error -y -i "$OUT/index.m3u8" \
  -vf "fps=1/$INTERVAL,scale=$TW:$TH:force_original_aspect_ratio=decrease,pad=$TW:$TH:(ow-iw)/2:(oh-ih)/2,tile=${COLS}x${ROWS}" \
  -q:v 5 "$OUT/thumbs/sheet_%03d.jpg"
awk -v total="$OFFSET" -v iv=$INTERVAL -v tw=$TW -v th=$TH -v cols=$COLS -v rows=$ROWS '
  function ts(s) { return sprintf("%02d:%02d:%06.3f", int(s/3600), int((s%3600)/60), s - int(s/60)*60) }
  BEGIN {
    print "WEBVTT\n"
    per = cols * rows
    for (i = 0; i * iv < total; i++) {
      sheet = int(i / per) + 1; n = i % per
      x = (n % cols) * tw; y = int(n / cols) * th
      end = (i + 1) * iv; if (end > total) end = total
      printf "%s --> %s\nthumbs/sheet_%03d.jpg#xywh=%d,%d,%d,%d\n\n", ts(i*iv), ts(end), sheet, x, y, tw, th
    }
  }' > "$OUT/thumbs.vtt"

echo "==> Grabbing poster frame"
ffmpeg -hide_banner -loglevel error -y -ss "$(awk -v s="$OFFSET" 'BEGIN{print s*0.1}')" -i "$OUT/index.m3u8" \
  -frames:v 1 -vf "scale=1280:-2" -q:v 3 "$OUT/poster.jpg"

rm -f "$LIST"
cat <<EOF

Done → $OUT
Upload that folder to your bucket (e.g. R2) under "$ARC/", then fill in data/arcs.json:

  "src": "https://<your-media-domain>/$ARC/index.m3u8",
  "poster": "https://<your-media-domain>/$ARC/poster.jpg",
  "thumbnails": "https://<your-media-domain>/$ARC/thumbs.vtt",
  "chapters": "https://<your-media-domain>/$ARC/chapters.json",
  "subtitles": [{ "label": "English", "lang": "en", "src": "https://<your-media-domain>/$ARC/subs.en.vtt" }]

Rename the chapter titles in chapters.json if you want (e.g. "Episode 1 – ...").
EOF
