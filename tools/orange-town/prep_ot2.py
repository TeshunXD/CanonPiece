"""prep_ot2.py EP: both sound tracks moved into place (s_<lang><ep>.npy) and speech maps on the SAME moved clock (v<j|e><ep>.npy, 32 ms steps)."""
import subprocess, sys, numpy as np
W = '/home/user/work/ot2'; SR = 48000
O = {'jpn': {4: [(0, 720), (111, 1252)], 5: [(0, 1195)], 6: [(0, 1213)], 7: [(0, 1162), (752, 1095)], 8: [(0, 1222)]}, 'eng': {e: [(0, 1184)] for e in range(4, 9)}}
if __name__ == '__main__':
    from faster_whisper.vad import get_vad_model
    M = get_vad_model(); e = int(sys.argv[1])
    for l in O:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/d{e}.mkv', '-map', f'0:a:m:language:{l}', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
        y = np.zeros((len(x) + SR, 2), np.float32); P = O[l][e] + [(1e9, 0)]
        for (t, ms), (u, _) in zip(P, P[1:]):
            a, b = int(t * SR), min(int(u * SR), len(y)); i = np.arange(a, b) - int(ms * SR / 1000); k = (i >= 0) & (i < len(x)); y[a:b][k] = x[i[k]]
        np.save(f'{W}/s_{l}{e}.npy', y)
        if l == 'jpn': y.mean(1).astype(np.float32).tofile(f'{W}/a{e}.shift')
        m = y.mean(1); m = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1); np.save(f'{W}/v{l[0]}{e}.npy', np.asarray(M(m[:len(m) // 512 * 512].astype(np.float32))).ravel())
    print(e, 'ok')
