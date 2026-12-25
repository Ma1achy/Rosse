import sys, glob, os, colorsys, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=1200,600; n=257; seeds=[int(x) for x in sys.argv[1:]]; font=ImageFont.load_default(size=26)
la=np.pi*(.5-(np.arange(H)+.5)/H); lo=2*np.pi*((np.arange(W)+.5)/W-.5); lo,la=np.meshgrid(lo,la); D=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)
a=np.argmax(np.abs(D),-1); g=lambda k:np.take_along_axis(D,((a+k)%3)[...,None],-1)[...,0]; m=np.abs(g(0)); f=2*a+(g(0)<0); U=(g(1)/m+1)*(n-1)/2; V=(g(2)/m+1)*(n-1)/2
i=np.minimum(U.astype(int),n-2); j=np.minimum(V.astype(int),n-2); p=U-i; q=V-j; o=(f*n+j)*n+i; nr=(f*n+np.rint(V).astype(int))*n+np.rint(U).astype(int); rd=lambda t:(t[o]*(1-p)+t[o+1]*p)*(1-q)+(t[o+n]*(1-p)+t[o+n+1]*p)*q
ramp=lambda x,pts:np.stack([np.interp(x,[k for k,_ in pts],[c[k] for _,c in pts]) for k in range(3)],-1)
SEA=[(-11000,(8,10,40)),(-6500,(18,42,96)),(-4000,(38,88,150)),(-2500,(72,132,186)),(-200,(150,200,220)),(0,(190,226,230))]; LAND=[(0,(84,130,80)),(400,(140,168,96)),(1000,(200,190,120)),(2000,(170,120,74)),(3500,(130,96,84)),(6000,(245,245,245))]
def height(h):
    c=np.where((h<0)[...,None],ramp(h,SEA),ramp(h,LAND)); dx=np.gradient(h,axis=1)/np.maximum(np.cos(la),.15); dy=np.gradient(h,axis=0); return np.clip(c*np.clip(1-(dx+dy)*.00035,.55,1.35)[...,None],0,255)
def tag(c,t): im=Image.fromarray(np.clip(c,0,255).astype('uint8')); d=ImageDraw.Draw(im); w=d.textlength(t,font=font); d.rectangle([0,0,w+20,38],fill=(0,0,0)); d.text((10,5),t,fill='white',font=font); return im
def sheet(rows,name,k):
    w,h=int(W*k),int(H*k); im=Image.new('RGB',(w*len(rows[0]),h*len(rows))); [im.paste(c.resize((w,h),Image.LANCZOS),(x*w,y*h)) for y,r in enumerate(rows) for x,c in enumerate(r)]; im.save(f'out/{name}.jpg',quality=88)
rows=[]
for s in seeds:
    h,w,r=(rd(t) if k!='w' else t[nr] for k in 'hwr' for t in [np.fromfile(f'out/e{s}.{k}.f32','f4')]); wet=np.where(w>=.5,1.,np.clip(2*w,0,1))[...,None]; c=height(h)*(1-wet)+np.array([40,190,235])*wet
    rain=np.where((h<0)[...,None],np.array([20,40,70.]),ramp(r,[(0,(222,196,140)),(.3,(206,186,110)),(.8,(130,160,80)),(1.8,(50,120,70)),(4,(10,80,80))])); v=np.fromfile(f'out/e{s}.v.f32','f4').reshape(-1,10); im=Image.fromarray(np.clip(c,0,255).astype('uint8')); d=ImageDraw.Draw(im); xy=lambda p:((np.arctan2(p[:,1],p[:,0])/2/np.pi+.5)*W,(.5-np.arcsin(np.clip(p[:,2],-1,1))/np.pi)*H)
    (x0,y0),(x1,y1)=xy(v[:,:3]),xy(v[:,3:6])
    for k in np.flatnonzero((v[:,9]>2500)&(abs(x0-x1)<W/2)): d.line([x0[k],y0[k],x1[k],y1[k]],fill=(40,190,235),width=1 if v[k,9]<2e4 else 2 if v[k,9]<8e4 else 3)
    c=np.asarray(im); rows.append([tag(c,f'Seed {s}: height, rivers over 2,500 m3/s, lakes'),tag(rain,f'Seed {s}: rain')]); A=np.cos(la); print(s,'land drawn',round(float(((h>0)*A).sum()/A.sum()),3),'inland water',round(float(((w>=.5)*A).sum()/A.sum()),3))
sheet(rows[:4],'worlds-1-4',.8); sheet(rows[4:],'worlds-5-8',.8)
def age(t):
    z=np.fromfile(f'out/a{t}.f32','f4').reshape(H,W,2); P=np.array([[int(255*v) for v in colorsys.hsv_to_rgb((k*.618)%1,.5,.8)] for k in range(20)]); return tag(height(z[...,0]),f'Seed 5, {t} million years ago' if t else 'Seed 5, now'),tag(P[z[...,1].astype(int)]*np.where((z[...,0]>-1500)[...,None],1.,.55),'Its plates')
A=[age(t) for t in (0,100,115,130,145,160,300,430)]; sheet([[*A[k],*A[k+1]] for k in range(0,8,2)],'ages',.5)
for x in glob.glob('out/*.f32'): os.remove(x)
