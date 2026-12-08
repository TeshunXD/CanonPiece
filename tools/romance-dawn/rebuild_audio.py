#!/usr/bin/env python3
"""Rebuild the audio of the final edit so it is sample-locked to the video.

Each segment's audio starts at the exact source time of that segment's first video frame and is
exactly frames * 2002 samples long (48000 Hz * 1001/24000 s = 2002 samples per frame), so audio and
video lengths match to the sample in every segment and nothing can drift at the joins.
The limiter runs with latency compensation, so it adds no delay. The video stream is copied untouched.
"""
import subprocess, sys
sys.path.insert(0, '/home/user/work')
from segments import SEGS, E, GAIN

W = '/home/user/work'
SPF = 2002  # samples per video frame at 48 kHz / 23.976 fps


def out(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def first_frame(src, a):
    pts = out(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-read_intervals', f'{max(a - 3, 0)}%{a + 1}',
               '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', src]).split()
    return min(p for p in (float(x.strip(',')) for x in pts if x.strip(',')) if p >= a - 1e-6)


lst = open(f'{W}/seg/audio_list.txt', 'w')
for i, (s, a, b, label, fi, fo) in enumerate(SEGS):
    nframes = int(out(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                       'stream=nb_read_packets', '-of', 'csv=p=0', f'{W}/seg/{i:02d}.mkv']))
    nsamp = nframes * SPF
    d = nsamp / 48000
    ff = first_frame(E[s], a)
    fade_in = fi or 0.015
    fade_out = fo or 0.015
    af = (f'aresample=48000,volume={GAIN[s]}dB,apad,atrim=end_sample={nsamp},asetpts=N/SR/TB,'
          f'afade=in:st=0:d={fade_in},afade=out:st={d - fade_out:.6f}:d={fade_out}')
    dst = f'{W}/seg/a{i:02d}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ff:.6f}', '-i', E[s], '-map', '0:m:language:jpn',
                    '-af', af, '-ac', '2', '-c:a', 'pcm_s16le', dst], check=True)
    got = int(out(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-count_packets', '-show_entries',
                   'stream=duration_ts', '-of', 'csv=p=0', dst]) or 0)
    print(f'seg{i:02d} start={ff:.4f} frames={nframes} samples={nsamp} wav_samples={got} {"OK" if got == nsamp else "MISMATCH"}')
    lst.write(f"file '{dst}'\n")
lst.close()

final = f'{W}/out/CanonPiece_Romance_Dawn_English_Subbed.mp4'
fixed = f'{W}/out/CanonPiece_Romance_Dawn_English_Subbed.fixed.mp4'
# No lead-in and no MP4 edit lists, so every player starts both streams at exactly 0.000 s:
#  * audio: the AAC encoder puts 1024 silent "priming" samples first; we drop the first 1024 samples of our
#    audio instead, so sample n of the soundtrack is heard at exactly n/48000 s.
#  * video: negative composition offsets, so the first frame is shown at 0.000 s with no B-frame delay.
aac = f'{W}/seg/audio_noprime.aac'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/seg/audio_list.txt',
                '-af', 'alimiter=limit=0.94:level=disabled:latency=1,atrim=start_sample=1024,asetpts=N/SR/TB',
                '-c:a', 'aac', '-b:a', '96k', '-ar', '48000', '-ac', '2', '-f', 'adts', aac], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-i', aac, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                '-use_editlist', '0', '-movflags', '+faststart+negative_cts_offsets',
                '-metadata', 'title=CanonPiece — Romance Dawn (English Subbed)', fixed], check=True)
print(out(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size:stream=codec_name,duration', '-of', 'compact', fixed]))
