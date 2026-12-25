"""edges.py OUT.jpg: every frame of the first and last 14 of each piece, from the finished video's own frames numbering in the sources"""
import sys, subprocess, numpy as np, build_rv as B
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
F=1001/24000; rows=[]
P=[]
for s in B.SEGS: P+=[(s[0],s[1],'start'),(s[0],s[2]-14,'end')]
def g(p):
    e,f,k=p; r=subprocess.run(['ffmpeg','-v','error','-ss',f'{max((f+(f>40))*F-.02,0):.4f}','-i',B.SRCS[e],'-frames:v','14','-vf','scale=112:63','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,63,112,3); return np.concatenate(list(a),1)
with ThreadPoolExecutor(3) as ex: R=list(ex.map(g,P))
im=Image.new('RGB',(2*14*112+20,(len(P)//2)*77)); d=ImageDraw.Draw(im)
for i,(p,a) in enumerate(zip(P,R)):
    x=(i%2)*(14*112+20); y=i//2*77; im.paste(Image.fromarray(a),(x,y+13)); d.text((x,y),f'{p[0]} {p[1]} {p[2]}',fill='yellow')
im.save(sys.argv[1])
