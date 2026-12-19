import numpy as np, subprocess, json, sys
src=sys.argv[1]; W,H=640,354
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
out=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.int16)
    sat=a.max(2)-a.min(2)
    m=sat>45
    bright=(a.min(2)>200)  # slash effect (cream/white)
    ys,xs=np.nonzero(m)
    if len(xs)<5: out.append(None); continue
    out.append([float(np.median(xs))*2,float(np.median(ys))*2,int(xs.min()*2),int(xs.max()*2),int(ys.min()*2),int(ys.max()*2),int(len(xs)),int(bright.sum())])
json.dump(out,open(sys.argv[2],'w'))
print(len(out), sum(o is None for o in out))
