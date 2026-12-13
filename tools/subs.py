import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import cv2, numpy as np, sys
cap=cv2.VideoCapture(sys.argv[1]); fps=30; i=0; prev=None; out=[]
while True:
    ok,f=cap.read()
    if not ok: break
    if i%3==0:
        b,g,r=[f[:,:,k].astype(int) for k in range(3)]
        m=((np.minimum(np.minimum(r,g),b)>228)|((r>200)&(g<90)&(b<90))|((r>220)&(b>170)&(g<170))|((b>220)&(r<160)&(g>150)))
        m=m.astype(np.uint8); m[:250]=0; m[1150:]=0
        n,lab,st,cen=cv2.connectedComponentsWithStats(m)
        boxes=[s for s in st[1:] if 22<=s[3]<=50 and s[4]>120 and s[2]<70]
        if len(boxes)>=2:
            ys=np.median([s[1] for s in boxes]); ys=float(ys); boxes=[s for s in boxes if abs(s[1]-ys)<=15] or boxes
            x0=min(s[0] for s in boxes); x1=max(s[0]+s[2] for s in boxes); sig=(len(boxes),x0//6,x1//6,int(ys)//10)
        else: sig=None
        if sig!=prev: out.append((round(i/fps,2),sig))
        prev=sig
    i+=1
for o in out: print(*o)
