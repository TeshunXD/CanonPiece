"""Syrup Village edit: episodes 9-17, manga chapters 23-41, paced after One Pace's Syrup Village (2 h 48 min).
Recaps, title cards, eyecatches, previews and the ending song are removed; only the opening at the start.
Following One Pace's cuts (found by matching their subtitles, same translation, line by line against these
episodes): the cliffhanger replays at the start of each Part C, the anime-only goldfish-story flashback (ep 11),
Kaya's nightmare (ep 12), the kids' pepper trick (ep 16), a replay of Usopp meeting Kaya (ep 11), the
fence-climbing detours (ep 13) and a few long non-dialogue stretches. Every cut is placed on a shot change
with no subtitle line or spoken word split (tools/arc-kit). Scenes stay in the anime's order."""
import subprocess, sys
W = '/home/user/work/sv'
E = {n: f'{W}/src/One Piece - {n:03d}.mkv' for n in range(9, 18)}
SUBS = {n: [f'e{n}.s4.ass', f'e{n}.s3.ass'] for n in E}
# dB per segment: brings the Japanese track to the Romance Dawn release's loudness (bodies -18 LUFS, opening -16.3)
GAIN_SRC = {9: -0.2, 10: 0.1, 11: -0.5, 12: -1.0, 13: -0.9, 14: -1.0, 15: -1.2, 16: -0.7, 17: -1.1}
# (source, start, end, label, fade_in, fade_out); fades in seconds (video + audio), 0 = hard cut
SEGS = [
 ( 9,     0.000,   111.027, 'Opening'       , 0, 0),
 ( 9,   111.027,   162.954, 'Ep9 Part A'    , 0, 0),
 ( 9,   172.005,   634.843, 'Ep9 Part B'    , 0, 0),
 ( 9,   712.795,  1024.232, 'Ep9 Part C'    , 0, 0),
 ( 9,  1038.329,  1373.080, 'Ep9 Part C'    , 0, 0),
 (10,   185.602,   544.627, 'Ep10 Part B'   , 0, 0),
 (10,   558.683,   892.016, 'Ep10 Part B'   , 0, 0),
 (10,   906.530,  1287.244, 'Ep10 Part C'   , 0, 0),
 (10,  1296.670,  1373.038, 'Ep10 Part C'   , 0, 0),
 (11,   226.601,   680.971, 'Ep11 Part B'   , 0, 0),
 (11,   695.569,   754.337, 'Ep11 Part C'   , 0, 0),
 (11,   877.710,   984.233, 'Ep11 Part C'   , 0, 0),
 (11,  1002.793,  1048.464, 'Ep11 Part C'   , 0, 0),
 (11,  1098.180,  1153.235, 'Ep11 Part C'   , 0, 0),
 (11,  1171.128,  1219.593, 'Ep11 Part C'   , 0, 0),
 (11,  1245.745,  1373.038, 'Ep11 Part C'   , 0, 0),
 (12,   156.197,   349.266, 'Ep12 Part B'   , 0, 0),
 (12,   446.613,   581.623, 'Ep12 Part B'   , 0, 0),
 (12,   600.517,   825.033, 'Ep12 Part B'   , 0, 0),
 (12,   832.790,  1372.954, 'Ep12 Part C'   , 0, 0),
 (13,   204.037,   586.211, 'Ep13 Part B'   , 0, 0),
 (13,   616.533,   856.606, 'Ep13 Part B'   , 0, 0),
 (13,   895.978,  1287.703, 'Ep13 Part C'   , 0, 0),
 (13,  1306.514,  1373.038, 'Ep13 Part C'   , 0, 0),
 (14,   163.246,   414.164, 'Ep14 Part B'   , 0, 0),
 (14,   425.759,   740.406, 'Ep14 Part B'   , 0, 0),
 (14,   770.061,  1373.080, 'Ep14 Part C'   , 0, 0),
 (15,   189.105,   633.007, 'Ep15 Part B'   , 0, 0),
 (15,   647.605,   740.615, 'Ep15 Part C'   , 0, 0),
 (15,   752.669,  1373.080, 'Ep15 Part C'   , 0, 0),
 (16,   225.683,   641.349, 'Ep16 Part B'   , 0, 0),
 (16,   651.109,   786.953, 'Ep16 Part B'   , 0, 0),
 (16,   837.712,  1050.341, 'Ep16 Part C'   , 0, 0),
 (16,  1104.270,  1373.038, 'Ep16 Part C'   , 0, 0),
 (17,   141.766,   577.702, 'Ep17 Part B'   , 0, 0),
 (17,   604.562,   918.668, 'Ep17 Part C'   , 0, 0),
 (17,   929.220,  1373.080, 'Ep17 Part C'   , 0, 1.5),
]
GAIN = [GAIN_SRC[s] for s, *_ in SEGS]
GAIN[0] = 1.0

# ms the Japanese audio runs EARLY versus the picture in the source files, per segment: 1184 ms (the English
# track's constant lead, fixed by the owner's Romance Dawn picks) + D, the English-minus-Japanese gap measured by
# cross-correlating the two tracks (arckit sync). Opening measured against Romance Dawn's approved opening.
# Episode 9's D alternates between +8 and +42 by scene; 1209 keeps every scene within 17 ms.
OFFSETS = {i: o for i, o in enumerate([696.0, 1209.0, 1209.0, 1209.0, 1209.0, 1220.0, 1220.0, 1220.0, 1220.0, 1187.0, 1187.0, 1187.0, 1187.0, 1187.0, 1187.0, 1187.0, 1210.0, 1210.0, 1210.0, 1210.0, 1195.0, 1195.0, 1195.0, 1195.0, 1217.0, 1217.0, 1214.0, 1214.0, 1214.0, 1214.0, 1192.0, 1192.0, 1186.0, 1186.0, 1221.0, 1221.0, 1221.0])}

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
