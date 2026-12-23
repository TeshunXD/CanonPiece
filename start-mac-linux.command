#!/bin/sh
cd "$(dirname "$0")" || exit 1
# To keep videos on another drive, remove "# " from the next line and change the folder:
# export VIDEOS_DIR="/Volumes/MyDrive/CanonPiece videos"
command -v node >/dev/null || { echo "Install Node.js from https://nodejs.org first, then open this again."; exit 1; }
exec node server.mjs
