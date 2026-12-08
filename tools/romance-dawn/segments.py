import subprocess, sys, glob, os, json
W='/home/user/work'
src=lambda pat: glob.glob(f'{W}/src/{pat}')[0]
E={1:src('One Piece - 001*'),2:src('One Piece - 002*'),3:src('One Piece - 003*'),878:src('61060*')}
SUBS={1:['e1.s4.ass','e1.s3.ass'],2:['e2.s4.ass','e2.s3.ass'],3:['e3.s3.ass','e3.s6.ass'],878:['878.ass']}
GAIN={1:6.6,2:-0.7,3:0.5,878:-0.8}
# (source, start, end, label, fade_in, fade_out) ; fades in seconds (video+audio); 0 = hard cut with 15ms audio de-click
SEGS=[
 (1,    0.000,  111.027, 'Opening',                0,   0),
 (878,180.220,  885.300, 'Flashback',              0.5, 1.2),
 (1,  111.027,  144.644, 'Ep1 Part A',             0.4, 0),
 (1,  153.653,  765.973, 'Ep1 Part B',             0,   0),
 (1,  780.529, 1372.996, 'Ep1 Part C',             0,   0),
 (2,  111.027,  157.198, 'Ep2 Part A',             0,   0),
 (2,  166.291,  779.945, 'Ep2 Part B',             0,   0),
 (2,  794.543, 1372.996, 'Ep2 Part C',             0,   0),
 (3,  178.970,  689.980, 'Ep3 Part B',             0,   0),
 (3,  704.578, 1445.986, 'Ep3 Part C + Ending',    0,   0.8),
]
def run(i):
    s,a,b,label,fi,fo=SEGS[i]; d=b-a
    subs=','.join(f"subtitles=filename={W}/subs/{f}:fontsdir={W}/fonts" for f in SUBS[s])
    geo = "scale=1280:720:flags=lanczos" if s==878 else "scale=960:720:flags=lanczos,pad=1280:720:160:0:black"
    vf=f"{subs},{geo},setsar=1,setpts=PTS-STARTPTS"
    if fi: vf+=f",fade=in:st=0:d={fi}"
    if fo: vf+=f",fade=out:st={d-fo:.3f}:d={fo}"
    af=f"asetpts=PTS-STARTPTS,volume={GAIN[s]}dB,afade=in:st=0:d={fi or 0.015},afade=out:st={d-(fo or 0.015):.3f}:d={fo or 0.015}"
    out=f'{W}/seg/{i:02d}.mkv'
    cmd=['ffmpeg','-v','error','-y','-ss',f'{a}','-copyts','-i',E[s],'-t',f'{d}','-map','0:v:0',
         '-vf',vf,'-r','24000/1001','-c:v','libx264','-preset','veryfast','-crf','10','-pix_fmt','yuv420p',
         '-an',out]
    subprocess.run(cmd,check=True)
    return out
if __name__=='__main__':
    if sys.argv[1:]==['list']:
        t=0
        for s,a,b,l,*_ in SEGS: print(f"{t:9.3f}  {l}  ({b-a:.3f}s)"); t+=b-a
        print(f"total {t:.3f}s = {t/60:.1f} min")
    else:
        for i in map(int,sys.argv[1:]): print('done',run(i),flush=True)
