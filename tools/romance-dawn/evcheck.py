# For known sharp events: time of the visual cut vs time of the sound onset, read like a player would.
import subprocess, sys, numpy as np
path=sys.argv[1]; ign=sys.argv[2:]==['ignore']
pre=['-ignore_editlist','1'] if ign else []
FD=1001/24000
for t in [454.768,475.358,4164.224]:
    t0=t-0.5
    # decode from start of a window; ignore_editlist needs decode-from-file timestamps -> use frame pts
    v=subprocess.run(['ffmpeg','-v','info',*pre,'-ss',f'{t0}','-i',path,'-t','1','-map','0:v:0','-vf','scale=64:36,format=gray,showinfo','-f','rawvideo','-'],capture_output=True)
    pts=[float(l.split('pts_time:')[1].split()[0]) for l in v.stderr.decode().splitlines() if 'pts_time:' in l]
    fr=np.frombuffer(v.stdout,np.uint8).reshape(-1,36,64).astype(float)
    d=np.abs(np.diff(fr,axis=0)).mean(axis=(1,2)); k=int(np.argmax(d))+1
    cut=t0+pts[k]
    a=subprocess.run(['ffmpeg','-v','error',*pre,'-ss',f'{t0}','-i',path,'-t','1','-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout
    a=np.abs(np.frombuffer(a,np.float32)); env=np.convolve(a,np.ones(48)/48,'same')
    on=t0+np.argmax(env>0.25*env.max())/48000
    print(f'{"ignore-elst" if ign else "honor-elst "} t={t}: cut {cut:.4f}  sound onset {on:.4f}  onset-cut {1000*(on-cut):+.1f} ms')
