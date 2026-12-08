#!/usr/bin/env python3
"""Rebuild the audio of the final edit so it is sample-locked to the video, with the source episodes'
Japanese-audio sync errors corrected.

Sync correction
  In the episode 1-3 source files the Japanese track is not aligned with the picture (it was laid onto the
  video by hand, with a different error per part: the opening is 484 ms late, episode 2 is 325 ms early, ...).
  The English track in those files is the video's own track, so every part is lined up against it:
  OFFSETS[i] is how much earlier (ms) the Japanese audio is than the picture; the audio for a frame shown at
  source time t is read from t - OFFSET. Episode 1 part B moves between 16 and 48 ms from shot to shot, so it
  uses a per-shot schedule (seg03_schedule.json) and switches only at scene cuts, with a 5 ms crossfade.
  Episode 878 (the flashback) is in sync in its source and is not shifted.

Sample lock
  Each segment's audio is exactly frames * 2002 samples (48000 Hz * 1001/24000 s per frame), so audio and video
  lengths match to the sample in every segment and nothing drifts at the joins.

Container
  No lead-in and no MP4 edit lists: the AAC priming (1024 samples) is cancelled by dropping the first 1024
  samples, and the video uses negative composition offsets, so every player starts both streams at 0.000 s.
"""
import subprocess, sys, json, numpy as np, wave
sys.path.insert(0, '/home/user/work')
from segments import SEGS, E, GAIN

W = '/home/user/work'
SR = 48000
SPF = 2002  # samples per video frame at 48 kHz / 23.976 fps
XF = 240    # 5 ms crossfade where the per-shot offset changes

# ms the Japanese audio runs EARLY versus the picture, per segment (measured against the English track)
OFFSETS = {0: -484.3, 1: 0.0, 2: 47.8, 3: 'seg03_schedule.json', 4: 16.3, 5: 324.8, 6: 324.85, 7: 324.6,
           8: 43.8, 9: 43.7}


def out(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def first_frame(src, a):
    pts = out(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-read_intervals', f'{max(a - 3, 0)}%{a + 1}',
               '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', src]).split()
    return min(p for p in (float(x.strip(',')) for x in pts if x.strip(',')) if p >= a - 1e-6)


def decode(src, t0, dur):
    """Japanese track, stereo float32 at 48 kHz, sample 0 = source time t0 (zero-padded before 0)."""
    pad = 0
    if t0 < 0:
        pad = int(round(-t0 * SR)); dur += t0; t0 = 0.0
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.6f}', '-i', src, '-t', f'{dur:.6f}',
                          '-map', '0:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    return np.concatenate([np.zeros((pad, 2), np.float32), x]) if pad else x


lst = open(f'{W}/seg/audio_list.txt', 'w')
for i, (s, a, b, label, fi, fo) in enumerate(SEGS):
    nframes = int(out(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                       'stream=nb_read_packets', '-of', 'csv=p=0', f'{W}/seg/{i:02d}.mkv']))
    nsamp = nframes * SPF
    ff = first_frame(E[s], a)
    off = OFFSETS[i]
    sched = json.load(open(f'{W}/{off}')) if isinstance(off, str) else [[ff, off]]
    sched[0][0] = min(sched[0][0], ff)
    maxD = max(d for _, d in sched) / 1000; minD = min(d for _, d in sched) / 1000
    base = ff - maxD - 0.5                                   # source time of decoded sample 0
    src = decode(E[s], base, nsamp / SR + (maxD - minD) + 1.0)
    y = np.zeros((nsamp, 2), np.float32)
    # piece k covers output samples [n_k, n_{k+1}); its audio is read from (source time - D_k)
    starts = [max(0, int(round((t - ff) * SR))) for t, _ in sched] + [nsamp]
    for k, (t, d) in enumerate(sched):
        n0, n1 = starts[k], starts[k + 1]
        if n1 <= n0:
            continue
        lo = max(0, n0 - XF)                                  # render a little earlier for the crossfade
        idx = np.arange(lo, n1) + int(round((ff - d / 1000 - base) * SR))
        ok = (idx >= 0) & (idx < len(src))
        piece = np.zeros((n1 - lo, 2), np.float32); piece[ok] = src[idx[ok]]
        if k == 0 or lo == n0:
            y[n0:n1] = piece[n0 - lo:]
        else:                                                # crossfade previous piece into this one
            r = np.linspace(0, 1, n0 - lo, dtype=np.float32)[:, None]
            y[lo:n0] = y[lo:n0] * (1 - r) + piece[:n0 - lo] * r
            y[n0:n1] = piece[n0 - lo:]
    y *= np.float32(10 ** (GAIN[s] / 20))
    fin = int(round((fi or 0.015) * SR)); fout = int(round((fo or 0.015) * SR))
    y[:fin] *= np.linspace(0, 1, fin, dtype=np.float32)[:, None]
    y[-fout:] *= np.linspace(1, 0, fout, dtype=np.float32)[:, None]
    dst = f'{W}/seg/a{i:02d}.wav'
    with wave.open(dst, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).round().astype('<i2').tobytes())
    print(f'seg{i:02d} {label:22} start={ff:.4f} frames={nframes} samples={nsamp} '
          f'offset={"per-shot (%d pieces)" % len(sched) if len(sched) > 1 else "%+.1f ms" % sched[0][1]}')
    lst.write(f"file '{dst}'\n")
    del src, y
lst.close()

final = f'{W}/out/CanonPiece_Romance_Dawn_English_Subbed.mp4'
fixed = f'{W}/out/CanonPiece_Romance_Dawn_English_Subbed.fixed.mp4'
aac = f'{W}/seg/audio_noprime.aac'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/seg/audio_list.txt',
                '-af', 'alimiter=limit=0.94:level=disabled:latency=1,atrim=start_sample=1024,asetpts=N/SR/TB',
                '-c:a', 'aac', '-b:a', '96k', '-ar', '48000', '-ac', '2', '-f', 'adts', aac], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-i', aac, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                '-use_editlist', '0', '-movflags', '+faststart+negative_cts_offsets',
                '-metadata', 'title=CanonPiece — Romance Dawn (English Subbed)', fixed], check=True)
print(out(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size:stream=codec_name,duration', '-of', 'compact', fixed]))
