"""Orange Town edit: episodes 4-8, cut to the manga's chapters 8-21 (recaps, title cards, eyecatches and the
episode 4 childhood flashback, already told in Romance Dawn, are removed). Only the opening at the start; every other cut is a hard cut between story scenes.
Ends on the last story scene (no ending song) so the release runs like One Pace's (about 1 h 28 min); the long
frozen cliffhanger frames at the end of episode 4 and of episode 6 Part B are shortened."""
import subprocess, sys
W = '/home/user/work/ot'
E = {n: f'{W}/src/One Piece - 00{n}.mkv' for n in (4, 5, 6, 7, 8)}
SUBS = {n: [f'e{n}.s4.ass', f'e{n}.s3.ass'] for n in E}
# dB per segment: brings the Japanese track to the Romance Dawn release's loudness (bodies -18 LUFS, opening -16.3)
GAIN_SRC = {4: -2.1, 5: -1.1, 6: -0.7, 7: -1.8, 8: -1.1}
# (source, start, end, label, fade_in, fade_out); fades in seconds (video + audio), 0 = hard cut
SEGS = [
 (4,    0.000,  111.027, 'Opening',                         0,   0),
 (4,  111.027,  234.359, 'Ep4 Nami and the Buggy pirates',  0,   0),
 (4,  243.368,  299.841, 'Ep4 Luffy and Zoro adrift',       0,   0.4),
 (4, 1147.000, 1368.300, 'Ep4 Luffy flies into town',       0.4, 0),
 (5,  150.316,  818.025, 'Ep5 Part B',                      0,   0),
 (5,  832.540, 1372.954, 'Ep5 Part C',                      0,   0),
 (6,  148.774,  208.249, 'Ep6 Part A (new scenes)',         0,   0),
 (6,  217.342,  796.600, 'Ep6 Part B',                      0,   0),
 (6,  812.561, 1365.030, 'Ep6 Part C',                      0,   0),
 (7,  162.787,  747.997, 'Ep7 Part B',                      0,   0),
 (7,  762.595, 1372.996, 'Ep7 Part C',                      0,   0),
 (8,  142.267,  586.043, 'Ep8 Part B',                      0,   0),
 (8,  600.558, 1372.996, 'Ep8 Part C',                      0,   1.5),
]
GAIN = [GAIN_SRC[s] for s, *_ in SEGS]
GAIN[0] = -0.6

# ms the Japanese audio runs EARLY versus the picture in the source files, per segment. In these releases the
# English track runs early by a constant 1184 ms (fixed by the owner's Romance Dawn picks: opening 700 ms, episode
# bodies 1200 ms), so the Japanese correction is 1184 ms + D, where D = English minus Japanese, measured by
# cross-correlating the two tracks of each episode (stable to +-2 ms within each part). The audio for a frame
# shown at source time t is read from t - OFFSET. 
E_ENG = 1184.0
D = [-464, 68, 68, 68, 11, 11, 29, 29, 29, -22, -89, 38, 38]   # per segment, see SEGS
OFFSETS = {i: E_ENG + d for i, d in enumerate(D)}

def run(i):
    s, a, b, label, fi, fo = SEGS[i]; d = b - a
    subs = ','.join(f"subtitles=filename={W}/subs/{f}:fontsdir={W}/fonts" for f in SUBS[s])
    vf = f"{subs},scale=960:720:flags=lanczos,pad=1280:720:160:0:black,setsar=1,setpts=PTS-STARTPTS"
    if fi: vf += f",fade=in:st=0:d={fi}"
    if fo: vf += f",fade=out:st={d-fo:.3f}:d={fo}"
    out = f'{W}/seg/{i:02d}.mkv'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a}', '-copyts', '-i', E[s], '-t', f'{d}', '-map', '0:v:0',
                    '-vf', vf, '-r', '24000/1001', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10',
                    '-pix_fmt', 'yuv420p', '-an', out], check=True)
    return out

if __name__ == '__main__':
    if sys.argv[1:] == ['list']:
        t = 0
        for s, a, b, l, *_ in SEGS: print(f"{t:9.3f}  {l}  ({b-a:.3f}s)"); t += b - a
        print(f"total {t:.3f}s = {t/60:.1f} min")
    else:
        for i in map(int, sys.argv[1:]): print('done', run(i), flush=True)
