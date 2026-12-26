"""notesheet.py [K N]: one picture per owner's note: 12 stills before the join, the removed footage (yellow frame numbers), 12 stills after, plus the lines spoken in it.
Out: W/notes/NN.jpg and W/notes/NN.txt. th<ep>.rgb holds small stills when they match; otherwise frames come from the source."""
import re, subprocess, sys, numpy as np; import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
from PIL import Image, ImageDraw
F = 1001 / 24000; W = B.W; st = list(B.starts()); K, N = map(int, sys.argv[1:3]) if len(sys.argv) > 2 else (0, 1)
T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':'))
def lines(e, a, b):
    o = []
    for x in open(B.SUBS[e], encoding='utf-8-sig', errors='replace'):
        if x.startswith('Dialogue:'):
            p = x.rstrip('\n').split(',', 9); s, t = T(p[1]) / F - 1, T(p[2]) / F - 1
            if t > a and s < b: o.append((round(s), round(t), re.sub(r'\{.*?\}', '', p[9]).replace('\\N', ' ')))
    return o
def grab(e, a, b, step):
    w, h = 214, 120; n = max((b - a) // step, 1); r = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{max(a * F - .01, 0):.3f}', '-i', B.SRCS[e], '-map', '0:v:0', '-vf', f"select='not(mod(n,{step}))',scale={w}:{h}", '-fps_mode', 'passthrough', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return [(a + i * step, Image.frombytes('RGB', (w, h), r[i * w * h * 3:(i + 1) * w * h * 3])) for i in range(len(r) // (w * h * 3))]
def row(im, y, G, col, tag):
    d = ImageDraw.Draw(im)
    for i, (f, g) in enumerate(G):
        x, yy = (i % 12) * 218, y + (i // 12) * 124; im.paste(g, (x + 2, yy + 2)); d.rectangle((x, yy, x + 217, yy + 123), outline=col, width=3); d.rectangle((x + 3, yy + 3, x + 62, yy + 17), fill='black'); d.text((x + 6, yy + 4), str(f), fill=col)
    return y + ((len(G) + 11) // 12) * 124
Q = []
for k, l in enumerate(open('notes.txt')):
    s = 0
    for x in l.split()[0].split(':'): s = s * 60 + int(x)
    J = [(st[i + 1] * F, i) for i in range(len(B.SEGS) - 1)]; near = [i for a, i in J if s - 2.6 <= a <= s + 3.1] or [min(J, key=lambda q: abs(q[0] - s - .5))[1]]; Q.append((k + 1, l.strip(), near))
if __name__ == '__main__':
    for k, l, near in Q[K::N]:
        im = Image.new('RGB', (2616, 2600), 'white'); d = ImageDraw.Draw(im); y = 0; t = [l]
        for i in near:
            A, C = B.SEGS[i], B.SEGS[i + 1]; tt = st[i + 1] * F; h = f'#{i+1} at {int(tt//3600)}:{int(tt%3600//60):02d}:{tt%60:05.2f}  {A[0]} {A[1]}-{A[2]}  |  {C[0]} {C[1]}-{C[2]}'; d.text((4, y + 2), l + '   ' + h, fill='black'); y += 16; t.append('JOIN ' + h)
            a0 = max(A[1], A[2] - 96); y = row(im, y, grab(A[0], a0, A[2], 8), 'lime', '')
            if A[0] == C[0] and 0 < C[1] - A[2] < 2400: g = C[1] - A[2]; n = 36 if g > 288 else 24; y = row(im, y, grab(A[0], A[2], C[1], max(g // n, 1))[:n], 'yellow', '')
            y = row(im, y, grab(C[0], C[1], min(C[2], C[1] + 96), 8), 'red', '')
            hi = C[1] if A[0] == C[0] and 0 < C[1] - A[2] < 2400 else A[2] + 200
            t += [f'  {s}-{e} {"KEPT before" if e <= A[2] else "removed" if s >= A[2] else "CROSSES the cut"}: {x}' for s, e, x in lines(A[0], a0, hi)] + ['  -- after'] + [f'  {s}-{e} {"CROSSES the cut in" if s < C[1] else "kept after"}: {x}' for s, e, x in lines(C[0], C[1], C[1] + 120)]
        im.crop((0, 0, 2616, y + 4)).save(f'{W}/notes/{k:02d}.jpg', quality=80); open(f'{W}/notes/{k:02d}.txt', 'w').write('\n'.join(t) + '\n'); print(k, near, flush=True)
