"""soft.py jpn|eng: music at the joins fades instead of stopping dead"""
import sys; sys.path[:0] = ['../arc-kit', '.']
import soften as S, build_gs as B
f = f'{B.W}/master_{sys.argv[1]}.wav'; x = S.rd(f); y, log = S.soften(x, [p * 2002 / 48000 for p in list(B.starts())[1:-1]], v=S.vad(x)); print(*log, sep='\n'); S.wr(f, y)
