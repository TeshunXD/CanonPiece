"""prep_wn.py EP: Japanese sound of one episode (half floats), its speech map and loudness. Fingerprints and shots come from ../arc-kit/pace.py prep."""
import subprocess, sys, numpy as np
from faster_whisper.vad import get_vad_model
W = '/home/user/work/wn'; SR = 48000; e = int(sys.argv[1])
import os
if os.path.exists(f'{W}/s_jpn{e}.npy'): sys.exit()
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{W}/src/{e}.mkv', '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
np.save(f'{W}/s_jpn{e}.npy', x.astype(np.float16)); m = x.mean(1); b = m[240 * SR:1370 * SR]; k = m[:len(m) // 3 * 3].reshape(-1, 3).mean(1)
np.save(f'{W}/vj{e}.npy', np.asarray(get_vad_model()(k[:len(k) // 512 * 512].copy())).ravel()); print(e, 'body rms dB', round(20 * np.log10(np.sqrt((b ** 2).mean())), 2), 'len', round(len(m) / SR, 3), 'peak', round(float(np.abs(x).max()), 2), flush=True)
