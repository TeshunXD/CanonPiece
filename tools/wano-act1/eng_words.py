"""eng_words.py K N: at every join where English talking is close to the edge, what is said in the finished mix and in the episode on both sides (part K of N)."""
import sys, numpy as np; import importlib, os, sys; sys.path[:0] = ['.', os.path.dirname(os.path.abspath(__file__))]; B = importlib.import_module(os.environ.get('BUILD', 'build_wn1'))
from faster_whisper import WhisperModel
K, N = map(int, sys.argv[1:3]); W = B.W; M = WhisperModel('small.en', cpu_threads=1, compute_type='int8'); mm = np.memmap(f'{W}/mix16.f32', np.float32, 'r'); F = 1001 / 24000; V = {}; X = {}
v = lambda e: V.setdefault(e, np.load(f'{W}/ve{e}.npy')); x = lambda e: X.setdefault(e, np.load(f'{W}/s_eng{e}.npy', mmap_mode='r'))
def talk(e, a, b): k = v(e)[int((a + F) / .032):int((b + F) / .032) + 1]; return (k > .5).any()
def say(y): return ' '.join(s.text.strip() for s in M.transcribe(y, language='en', beam_size=1, condition_on_previous_text=False, temperature=0)[0])
def src(e, a, b): y = np.asarray(x(e)[int((a + F) * 48000):int((b + F) * 48000)], np.float32).mean(1); y = y[:len(y) // 3 * 3].reshape(-1, 3).mean(1); return y * 1.5
J = []
for i, p in enumerate(list(B.starts())[1:]):
    A, C = B.SEGS[i], B.SEGS[i + 1]; ta, tb = A[2] * F, C[1] * F
    o = talk(A[0], ta - .25, ta) and talk(A[0], ta, ta + .3); n = talk(C[0], tb, tb + .25) and talk(C[0], tb - .3, tb)
    if o or n: J.append((i, p * F, A, C, ta, tb, o, n))
if K == 0: print(len(J), 'joins to read', flush=True)
for i, t, A, C, ta, tb, o, n in J[K::N]:
    print(f'#{i+1} {int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f} {A[0]} {A[2]} | {C[0]} {C[1]}\n   MIX   {say(np.array(mm[int((t-4)*16000):int((t+4)*16000)]))}' + (f'\n   OUT   {say(src(A[0], ta - 4, ta + 3))}' if o else '') + (f'\n   IN    {say(src(C[0], tb - 3, tb + 4))}' if n else ''), flush=True)
