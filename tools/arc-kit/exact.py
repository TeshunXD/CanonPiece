"""exact.py: stills that carry the encoder's own frame numbers (a seek alone can start one frame early). exact(B, ep, first, count, w, h) -> [(frame, picture)].
Run: exact.py BUILD_MODULE OUT.jpg ep:frame ... draws frames -9..+8 around each given edge."""
import importlib, subprocess, sys, numpy as np
from PIL import Image, ImageDraw
RAW = {}
def exact(B, e, a, n, w=160, h=90):
    if e not in RAW: RAW[e] = np.memmap(f'{B.W}/src{e}.raw', np.uint8, 'r').reshape(-1, 768)
    m = n + 8; a0 = max(a - 3, 0)
    def run(t, f): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-ss', t, '-i', B.SRCS[e], '-map', '0:v:0', '-vf', f, '-frames:v', str(m), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8)
    t = f'{max((a0 + B.LATE) * 1001 / 24000 - .01, 0):.3f}'; g = run(t, 'crop=iw:ih*0.6:0:ih*0.15,scale=48:16:flags=area,format=gray').reshape(-1, 768).astype(np.float32); p = run(t, f'scale={w}:{h},format=rgb24').reshape(-1, h, w, 3)
    o, last = [], None   # number every still by its own fingerprint; a seek can also skip a frame half way
    for i in range(min(len(g), len(p))):
        C = [a0 + i + k for k in range(-2, 4) if a0 + i + k >= 0 and (last is None or a0 + i + k > last) and a0 + i + k < len(RAW[e])]; E = [float(np.abs(g[i] - RAW[e][c].astype(np.float32)).mean()) for c in C]
        if last is None: j = min(C, key=lambda c: np.abs(g[:6] - RAW[e][c:c + 6].astype(np.float32)).mean())
        else: j = C[int(np.argmin([x + .05 * abs(c - last - 1) for x, c in zip(E, C)]))]
        last = j; o.append((j, Image.fromarray(p[i])))
    return [q for q in o if a <= q[0] < a + n]
if __name__ == '__main__':
    sys.path.insert(0, '.'); B = importlib.import_module(sys.argv[1]); Q = [tuple(map(int, q.split(':'))) for q in sys.argv[3:]]; im = Image.new('RGB', (160 * 18, 104 * len(Q)), 'black'); d = ImageDraw.Draw(im)
    for j, (e, f) in enumerate(Q):
        for i, (n, g) in enumerate(exact(B, e, f - 9, 18)): im.paste(g, (i * 160, j * 104 + 13)); d.text((i * 160 + 3, j * 104 + 1), f'{e}:{n}' if n != f else f'{e}:{n} <', fill='red' if n == f else 'yellow')
    im.resize((im.size[0] * 5 // 8, im.size[1] * 5 // 8)).save(sys.argv[2], quality=88)
