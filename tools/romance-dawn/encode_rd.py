"""encode_rd.py sub|dub [workers]: AV1 (SVT, 10-bit, 1920x1080, 4:3 episodes pillarboxed) + Opus 80k straight from the sources. Finished groups are reused, so a stopped run resumes."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from build_rd import SEGS, SRCS, CARD, HOLD, DIP, W, FD
KIND = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 2; PRESET, CRF = os.environ.get('RD_ENC', '8,55').split(',')
NAME = {'sub': 'CanonPiece_Romance_Dawn_English_Subbed', 'dub': 'CanonPiece_Romance_Dawn_English_Dubbed'}[KIND]; OUT = f'{W}/{NAME}.mp4'; D = f'{W}/enc_{KIND}'; os.makedirs(D, exist_ok=True)
FONTS = f'{W}/fonts'; CREDIT = ''.join(f",drawtext=fontfile={FONTS}/OpenSans-Semibold.ttf:text='{t}':fontsize=60:fontcolor=0xF2F2F2:x=1746-tw/2:y={y}:enable='gte(t,{CARD[1]*FD-.01:.3f})'" for t, y in (('Edited by', 470), ('Teshun', 546)))
def piece(g):
    ep, a, b = g[0][0], g[0][1], g[-1][2]; n = sum(s[2] - s[1] for s in g); last = b == CARD[2]; f = f'{D}/{ep}_{a}_{b}_{n}_{PRESET}_{CRF}.ivf'
    if not os.path.exists(f):
        v = f"setpts=N*1001/24000/TB,select='{'+'.join(f'between(n,{s[1]},{s[2]-1})' for s in g)}'"
        if KIND == 'sub': v += f',subtitles={W}/sub{ep}.ass:fontsdir={FONTS}'
        for s in g:
            # enable= keeps a fade from blacking out the other pieces of the same pass
            if s[6]: v += f",fade=t=in:st={s[1]*FD:.4f}:d={s[6]}:enable='between(t,{s[1]*FD-.01:.4f},{s[1]*FD+s[6]+.1:.4f})'"
            if s[7] >= 1 or s[7] == DIP: v += f",fade=t=out:st={(s[2]-1)*FD-s[7]:.4f}:d={s[7]}:enable='between(t,{s[2]*FD-s[7]-.2:.4f},{s[2]*FD-.01:.4f})'"
        if ep != 878: v += ',pad=1920:1080:240:0:black'
        if last: v += CREDIT
        v += ',setpts=N*1001/24000/TB' + (f',tpad=stop={HOLD}:stop_mode=clone,fade=t=out:s={n+HOLD-14}:n=13' if last else '') + ',format=yuv420p10le'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', SRCS[ep], '-map', '0:v:0', '-frames:v', str(n + HOLD * last), '-vf', v, '-r', '24000/1001', '-c:v', 'libsvtav1', '-preset', PRESET, '-crf', CRF, '-g', '240',
            '-svtav1-params', 'tune=0', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', f + '.part.ivf'], check=True, stderr=subprocess.DEVNULL)
        os.rename(f + '.part.ivf', f)
    print('done', os.path.basename(f), os.path.getsize(f), flush=True); return f
G = []
for s in SEGS:   # neighbours from one episode are encoded in one pass over the source
    if G and G[-1][-1][0] == s[0] and G[-1][-1][2] <= s[1] and sum(x[2] - x[1] for x in G[-1]) < 7000: G[-1].append(s)
    else: G.append([s])
if __name__ == '__main__':
    with ThreadPoolExecutor(N) as ex: done = list(ex.map(piece, G))
    open(f'{D}/p.txt', 'w').write(''.join(f"file '{j}'\n" for j in done)); lang = {'sub': 'jpn', 'dub': 'eng'}[KIND]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24000/1001', '-f', 'concat', '-safe', '0', '-i', f'{D}/p.txt', '-i', f'{W}/master_{lang}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'volume=1.8dB,alimiter=limit=0.84:level=0:latency=1',
        '-c:a', 'libopus', '-b:a', '80k', '-metadata:s:a:0', f'language={lang}', '-movflags', '+faststart', '-metadata', f"title=CanonPiece Romance Dawn (English {'Subbed' if KIND == 'sub' else 'Dubbed'})", OUT], check=True)
    print(OUT, os.path.getsize(OUT))
