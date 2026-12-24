"""prep_sv2.py EP: sound moved into place (s_jpn<ep>.npy), speech map on that clock (vj<ep>.npy, 32 ms), check of the eng-jpn gap."""
import subprocess, sys, numpy as np
W = '/home/user/work/sv2'; SR = 48000
O = {9: [(0, 696), (111, 1209)], 10: [(0, 1220)], 11: [(0, 1187)], 12: [(0, 1210)], 13: [(0, 1195)], 14: [(0, 1217), (770, 1214)], 15: [(0, 1214)], 16: [(0, 1192), (837, 1186)], 17: [(0, 1221)]}
rd = lambda e, l, ch, sr: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/d{e}.mkv', '-map', f'0:a:m:language:{l}', '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
if __name__ == '__main__':
    from faster_whisper.vad import get_vad_model
    e = int(sys.argv[1]); x = rd(e, 'jpn', 2, SR).reshape(-1, 2); y = np.zeros((len(x) + SR, 2), np.float32); P = O[e] + [(1e9, 0)]
    for (t, ms), (u, _) in zip(P, P[1:]):
        a, b = int(t * SR), min(int(u * SR), len(y)); i = np.arange(a, b) - int(ms * SR / 1000); k = (i >= 0) & (i < len(x)); y[a:b][k] = x[i[k]]
    np.save(f'{W}/s_jpn{e}.npy', y); y.mean(1).astype(np.float32).tofile(f'{W}/a{e}.shift')
    m = y.mean(1); m = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1); M = get_vad_model(); np.save(f'{W}/vj{e}.npy', np.asarray(M(m[:len(m) // 512 * 512].astype(np.float32))).ravel())
    g = rd(e, 'eng', 1, 8000); j = x.mean(1)[:len(x) // 6 * 6].reshape(-1, 6).mean(1); o = []
    for t in range(0, 1400, 40):   # eng - jpn gap, 40 s windows
        a, b = g[t*8000:(t+40)*8000], j[t*8000:(t+40)*8000]; n = min(len(a), len(b))
        if n < 80000: continue
        N = 1 << 20; A, Bf = np.fft.rfft(np.diff(a[:n]), N), np.fft.rfft(np.diff(b[:n]), N); c = np.fft.irfft(Bf * np.conj(A), N); c = np.r_[c[-16000:], c[:16000]]; k = int(c.argmax()); r = c[k] / np.sqrt((np.diff(a[:n])**2).sum() * (np.diff(b[:n])**2).sum() + 1e-9)
        o.append(f'{t}:{-(k-16000)/8:.0f}({r:.2f})')
    v = np.asarray(M(rd(e, 'eng', 1, 16000)[:len(g) * 2 // 512 * 512])).ravel()
    print(e, 'want D', [ms - 1184 for _, ms in O[e]], '\n  D', ' '.join(o), f"\n  eng rms {20*np.log10(np.sqrt((g**2).mean())+1e-9):.1f} dB, jpn {20*np.log10(np.sqrt((j**2).mean())+1e-9):.1f}, eng speech per 5 min", [round(float((v[int(i*300/.032):int((i+1)*300/.032)] > .5).mean()), 2) for i in range(5)])
