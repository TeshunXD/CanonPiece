import subprocess, json, numpy as np, glob
path=glob.glob('/home/user/work/src/One Piece - 001*')[0]; a,b=153.654,765.973
FD=1001/24000
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',path,'-t',str(b-a),'-map','0:v:0','-vf','scale=64:36,format=gray','-f','rawvideo','-'],capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,36,64).astype(np.float32)
diff=np.abs(np.diff(fr,axis=0)).mean(axis=(1,2)); cuts=[0.0]
for k in range(2,len(diff)-2):
    nb=max(diff[k-2],diff[k-1],diff[k+1],diff[k+2])
    if diff[k]>12 and diff[k]>2.5*nb: cuts.append((k+1)*FD)
cuts=np.array(cuts+[b-a])+a
dm=json.load(open('/home/user/work/seg03_dmap.json'))
def lab(d):
    if abs(d-17)<=5: return 17
    if abs(d-49)<=5: return 49
    return None
lbl=[]
for s,e in zip(cuts[:-1],cuts[1:]):
    v=[lab(d) for t,d,*_ in dm if s<=t<e]; v=[x for x in v if x]
    lbl.append(max(set(v),key=v.count) if v else None)
for i in range(len(lbl)):
    if lbl[i] is None:
        p=next((lbl[j] for j in range(i-1,-1,-1) if lbl[j]),None); q=next((lbl[j] for j in range(i+1,len(lbl)) if lbl[j]),None)
        lbl[i]=p or q
sched=[]
for s,l in zip(cuts[:-1],lbl):
    if not sched or sched[-1][1]!=l: sched.append([round(float(s),4),l])
print(len(sched),'pieces:',' '.join(f'{t:.1f}:{d}' for t,d in sched))
json.dump(sched,open('/home/user/work/seg03_schedule.json','w'))
