"""prep_rs.py EP: Japanese and English sound of one episode (already in sync in these files) and their speech maps"""
import subprocess, sys, numpy as np
from faster_whisper.vad import get_vad_model
W = '/home/user/work/rs'; SR = 48000; e = int(sys.argv[1]); M = get_vad_model()
for l in ('jpn', 'eng'):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/{e}.mkv', '-map', '0:1' if l == 'jpn' else '0:2', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    np.save(f'{W}/s_{l}{e}.npy', x); m = x.mean(1); b = m[240 * SR:1390 * SR]; m = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1)
    np.save(f'{W}/v{l[0]}{e}.npy', np.asarray(M(m[:len(m) // 512 * 512].astype(np.float32).copy())).ravel()); print(e, l, 'body rms dB', round(20 * np.log10(np.sqrt((b ** 2).mean())), 2), flush=True)
