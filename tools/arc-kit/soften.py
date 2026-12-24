"""Stop music from being chopped at joins. soften(x, times, sr) works on a finished stereo mix (float32, n x 2).
At each join where sound is still playing: fade it down over the last wordless stretch (up to 1.8 s), let a short reverb tail of it
ring out over the next scene, and ease the next scene in. Quiet joins and spoken words are left alone.
  soften.py IN.wav OUT.wav t1 t2 ...   (join times in seconds, 48 kHz)"""
import subprocess, sys
import numpy as np
def vad(x, sr=48000):
    from faster_whisper.vad import get_vad_model
    m = x.mean(1); m = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1).astype(np.float32); return np.asarray(get_vad_model()(m[:len(m) // 512 * 512])).ravel()
db = lambda y: 20 * np.log10(np.sqrt((np.asarray(y, np.float64) ** 2).mean()) + 1e-6)
def soften(x, times, sr=48000, floor=-42, v=None, full=()):
    n = int(1.7 * sr); r = np.random.default_rng(1); ir = r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]
    k = np.ones(24) / 24; ir = np.stack([np.convolve(ir[:, c], k, 'same') for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); out = x.copy(); log = []
    for t in times:
        p = int(round(t * sr)); lv = db(x[p - int(.45 * sr):p - int(.03 * sr)])
        if p < sr * 3 or p > len(x) - sr * 3 or lv < floor: log.append((t, round(lv, 1), 'quiet')); continue
        seg = lambda a, b: v is None or (v[max(int(a / .032), 0):int(b / .032) + 1] > .4).any()
        M = 0.
        while M < 1.8 and not seg(t - M - .1, t - M): M += .05
        M = max(M, .1); I = 0.
        while I < .5 and not seg(t + I, t + I + .06): I += .05
        I = max(I, .02); a = int(M * sr); b = int(I * sr); talk = M < .3
        e = np.cos(np.linspace(0, np.pi / 2, a))[:, None] ** 1.3; dry = x[p - a:p] * e
        s = x[p - int(1.2 * sr):p].astype(np.float64); s[:2400] *= np.linspace(0, 1, 2400)[:, None]; L = len(s) + n; N = 1 << (L - 1).bit_length()
        w = np.fft.irfft(np.fft.rfft(s, N, 0) * np.fft.rfft(ir, N, 0), N, 0)[:L]; q0 = len(s); w = w[q0 - int(.35 * sr):]; w[:int(.35 * sr)] *= np.linspace(0, 1, int(.35 * sr))[:, None] ** 2
        g = 10 ** ((lv - (11 if talk else 7) - db(w[int(.35 * sr):int(.6 * sr)])) / 20)
        out[p - a:p] = dry; out[p:p + b] *= np.sin(np.linspace(0, np.pi / 2, b))[:, None]
        c = p - int(.35 * sr); z = min(len(w), len(out) - c); out[c:c + z] += (w[:z] * g).astype(np.float32); log.append((t, round(lv, 1), f'fade {M:.2f} in {I:.2f}'))
    return out, log
def rd(f, *o): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *o, '-i', f, '-vn', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def wr(f, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', '-rf64', 'auto', f], input=np.asarray(x, np.float32).tobytes(), check=True)
if __name__ == '__main__':
    x = rd(sys.argv[1]); y, l = soften(x, list(map(float, sys.argv[3:])), v=vad(x)); wr(sys.argv[2], y); print(*l, sep='\n')
