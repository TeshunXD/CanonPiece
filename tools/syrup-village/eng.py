import sys; from prep_sv2 import *
from faster_whisper.vad import get_vad_model
e=int(sys.argv[1]); x=rd(e,'eng',2,SR).reshape(-1,2); d=int(1.184*SR); y=np.zeros((len(x)+SR,2),np.float32); y[d:d+len(x)]=x[:len(y)-d]; np.save(f'{W}/s_eng{e}.npy',y)
m=y.mean(1); m=m[:len(m)//3*3].reshape(-1,3).mean(1); np.save(f'{W}/ve{e}.npy',np.asarray(get_vad_model()(m[:len(m)//512*512].astype(np.float32).copy())).ravel()); print(e,'ok')
