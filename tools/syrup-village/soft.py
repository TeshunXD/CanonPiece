import sys,numpy as np; sys.path[:0]=['/home/user/CanonPiece/tools/arc-kit','/home/user/CanonPiece/tools/syrup-village']
import soften as S, build_sv2 as B
W=B.W; f=f'{W}/master_jpn.wav'; x=S.rd(f); js=[p*2002/48000 for p in list(B.starts())[1:-1]]
y,log=S.soften(x,js,v=S.vad(x)); print(*log,sep='\n'); S.wr(f,y)
