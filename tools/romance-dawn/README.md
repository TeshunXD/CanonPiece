# Romance Dawn edit — how it was made

Run in order from a working folder with the sources in `src/` and extracted subtitles/fonts in `subs/` and `fonts/`:

1. `segments.py 0 1 2 …` renders each kept piece (video only, subtitles burned in, 1280×720).
   The cut list and per-source audio gain are at the top of the file. `segments.py list` prints the timeline.
2. `encode.sh` runs the 2-pass H.264 encode sized under 300 MB, then calls
   `rebuild_audio.py`, which rebuilds the audio so every piece starts on its first video frame and is exactly
   frames × 2002 samples long (48 kHz ÷ 23.976 fps = 2002 samples per frame). Audio and video therefore
   can't drift at any join. The limiter runs with latency compensation, so it adds no delay.
3. `avsync_check.py <file>` measures A/V sync against the original episodes at 50 checkpoints
   (picture matched by 3-second frame sequences, audio by waveform cross-correlation). Last result: worst ±2.2 ms.
