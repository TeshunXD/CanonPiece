#!/usr/bin/env python3
"""Measure audio/video sync of the final edit against the original episodes.

For checkpoints in every segment:
  * video: which source frame is on screen at final time T (image match against nearby source frames)
  * audio: where the source audio actually is at final time T (waveform cross-correlation)
The difference is the A/V error (positive = audio late, negative = audio early).
"""
import subprocess, sys, numpy as np
sys.path.insert(0, '/home/user/work')
from segments import SEGS, E

FD = 1001 / 24000
SR = 8000
FINAL = sys.argv[1]
SEGFILES = [f'/home/user/work/seg/{i:02d}.mkv' for i in range(len(SEGS))]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, check=True).stdout


def audio(path, t, dur, stream='0:a:0'):
    raw = run(['ffmpeg', '-v', 'error', '-ss', f'{t:.6f}', '-i', path, '-t', f'{dur:.6f}', '-map', stream,
               '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'])
    return np.frombuffer(raw, np.float32)


def frames(path, t, n, crop):
    # n grayscale 96x72 thumbnails starting at t (accurate seek)
    raw = run(['ffmpeg', '-v', 'error', '-ss', f'{t:.6f}', '-i', path, '-frames:v', str(n), '-map', '0:v:0',
               '-vf', f'{crop}scale=96:72,format=gray', '-f', 'rawvideo', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, 72, 96)[:, :50].astype(np.float32)  # top part: no subtitles


def first_frame(src, a):
    out = run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-read_intervals', f'{max(a - 3, 0)}%{a + 1}',
               '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', src]).decode().split()
    pts = sorted(float(x.strip(',')) for x in out if x.strip(','))
    return min(p for p in pts if p >= a - 1e-6)


def main():
    seg_frames = [int(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                           'stream=nb_read_packets', '-of', 'csv=p=0', f]).decode()) for f in SEGFILES]
    starts = np.concatenate([[0], np.cumsum(seg_frames)]) * FD
    worst = 0
    print(f'{"seg":4} {"final t":>9} {"video":>8} {"audio":>9} {"A/V error":>10}')
    for i, (s, a, b, label, fi, fo) in enumerate(SEGS):
        ff = first_frame(E[s], a)
        seglen = seg_frames[i] * FD
        crop = '' if s == 878 else 'crop=960:720:160:0,'
        for x in (2.0, seglen * 0.25, seglen * 0.5, seglen * 0.75, seglen - 5.0):
            x = round(x / FD) * FD                       # on a frame boundary within the segment
            T = starts[i] + x
            # --- video: which source frame is shown at T? search +-3 frames
            N, L = 72, 6                                  # 3 s of frames, search +-6 frames
            fin = frames(FINAL, T, N, crop)
            src = frames(E[s], ff + x - L * FD, N + 2 * L, '')
            fin_d = np.abs(np.diff(fin, axis=0)).mean(axis=(1, 2))      # motion signature
            errs = []
            for lag in range(2 * L + 1):
                seq = src[lag:lag + len(fin)]
                errs.append(np.mean((fin - seq) ** 2) + 50 * np.mean((fin_d - np.abs(np.diff(seq, axis=0)).mean(axis=(1, 2))) ** 2))
            vshift = (int(np.argmin(errs)) - L) * FD      # source frame on screen = ff + x + vshift
            # --- audio: cross-correlate 3 s of final audio against source audio (+-250 ms search)
            W, S = 3.0, 0.25
            fa = audio(FINAL, T, W)
            sa = audio(E[s], ff + x - S, W + 2 * S, '0:a:0')
            n = len(fa)
            fa = (fa - fa.mean()) / (fa.std() + 1e-9)
            best, lag = -1, 0
            corr = np.correlate(sa - sa.mean(), fa, mode='valid')
            # normalise by local energy of the source window
            energy = np.sqrt(np.convolve((sa - sa.mean()) ** 2, np.ones(n), mode='valid')) + 1e-9
            corr = corr / energy
            k = int(np.argmax(corr))
            # sub-sample refinement
            if 0 < k < len(corr) - 1:
                y0, y1, y2 = corr[k - 1], corr[k], corr[k + 1]
                k = k + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
            ashift = k / SR - S                            # source audio heard at T = ff + x + ashift
            err = vshift - ashift                          # >0: audio late vs picture
            worst = max(worst, abs(err))
            print(f'{i:02d}   {T:9.2f} {vshift*1000:+7.1f}ms {ashift*1000:+8.1f}ms {err*1000:+9.1f}ms  r={corr.max():.2f}  {label}')
    print(f'worst A/V error: {worst*1000:.1f} ms')


main()
