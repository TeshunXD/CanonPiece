import subprocess,numpy as np,sys
# ms each track must be delayed, by source time range
O={('jpn',1):[(0,700),(111.0,1232),(153.6,1216),(780.5,1200)],('jpn',2):[(0,700),(111,1508)],('jpn',3):[(0,700),(111,1228)],('jpn',878):[(0,0)],
   ('eng',1):[(0,1184)],('eng',2):[(0,1184)],('eng',3):[(0,1184)],('eng',878):[(0,-230)]}
l,e=sys.argv[1],int(sys.argv[2]);SR=48000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'src/d{e}.mkv','-map',f'0:a:m:language:{l}','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
y=np.zeros((len(x)+SR,2),np.float32);P=O[l,e]+[(1e9,0)]
for (t,ms),(u,_) in zip(P,P[1:]):
    a,b=int(t*SR),min(int(u*SR),len(y));i=np.arange(a,b)-int(ms*SR/1000);k=(i>=0)&(i<len(x));y[a:b][k]=x[i[k]]
np.save(f's_{l}{e}.npy',y)
if l=='jpn':y.mean(1).astype(np.float32).tofile(f'a{e}.shift')
