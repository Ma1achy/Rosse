# A plain look over the pieces from the old camera: height field, one sun, clear air, flat water. For the shape of the land only.
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
R=6.371e6; D=np.pi/180; font=ImageFont.load_default(size=26)
V={'home':dict(eye=[407331.079,5408449.164,3343085.808],fwd=[.378670685,-.578004248,.722855173],up=[.063932177,.848876864,.524710155],sun=[.91850412,-.185492584,.349202926]),
   'home-young':dict(eye=[407328.522,5408415.209,3343064.82],fwd=[.342928731,-.610621885,.713821266],up=[.063932177,.848876864,.524710155],sun=[.914336976,.382002866,.134393842])}
def load(k):
    L=[]
    for l in LEVELS: j=json.load(open(f'out/{k}-{l}.json')); a=np.fromfile(f'out/{k}-{l}.f32','f4').reshape(j['n'],j['n'],5); L.append((j,a))
    return L
def read(L,p):
    r=np.linalg.norm(p,axis=-1); out=np.full(p.shape[:-1]+(5,),0.); out[...,0]=-50; done=np.zeros(p.shape[:-1],bool); q=p*np.array([1,-1,1])
    for j,a in L:
        ax=j['face']>>1; s=q[...,ax]*(-1 if j['face']&1 else 1); h=32*2**j['level']; n=j['n']; x=(q[...,(ax+1)%3]/s+1)*h-j['X']; y=(q[...,(ax+2)%3]/s+1)*h-j['Y']; ok=(~done)&(x>1)&(y>1)&(x<n-2)&(y<n-2); X=x[ok]; Y=y[ok]; i=X.astype(int); k=Y.astype(int); u=(X-i)[:,None]; v=(Y-k)[:,None]
        out[ok]=(a[k,i]*(1-u)+a[k,i+1]*u)*(1-v)+(a[k+1,i]*(1-u)+a[k+1,i+1]*u)*v; done|=ok
    return r-R,out
def view(k,W=1280,H=720):
    L=load(k); v=V[k]; e,f,u=(np.array(v[x],float) for x in('eye','fwd','up')); r=np.cross(f,u); r/=np.linalg.norm(r); U=np.cross(r,f); t=np.tan(37.349*D/2); X,Y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2); d=f+X[...,None]*t*W/H*r+Y[...,None]*t*U; d/=np.linalg.norm(d,axis=-1,keepdims=True); d=d.reshape(-1,3); T=np.full(len(d),5.); live=np.ones(len(d),bool); sea=np.zeros(len(d),bool)
    for _ in range(900):
        i=np.flatnonzero(live); 
        if not len(i): break
        a,g=read(L,e+T[i,None]*d[i]); gap=a-np.maximum(g[:,0],0); hit=gap<.0012*T[i]; sea[i[hit]]=g[hit,0]<0; live[i[hit]]=False; far=(T[i]>1.6e5)|((gap>9000)); live[i[far]]=False; T[i[far]]=1e9; go=~hit&~far; T[i[go]]+=np.maximum(.45*gap[go],.001*T[i[go]])
    ok=T<1e8; S=np.array(v['sun']); col=np.zeros((len(d),3)); sky=np.array([.55,.68,.9]) if k=='home' else np.array([.72,.68,.6]); col[:]=sky; p=e+T[ok,None]*d[ok]; up=p/np.linalg.norm(p,axis=-1,keepdims=True); w=np.maximum(.0011*T[ok],.6)[:,None]; E=np.cross([0,0,1.],up); E/=np.linalg.norm(E,axis=-1,keepdims=True); N=np.cross(up,E); hh=lambda q:np.maximum(read(L,q)[1][:,0],0)
    gx=(hh(p+w*E)-hh(p-w*E))/(2*w[:,0]); gy=(hh(p+w*N)-hh(p-w*N))/(2*w[:,0]); n=up-E*gx[:,None]-N*gy[:,None]; n/=np.linalg.norm(n,axis=-1,keepdims=True); _,g=read(L,p); base=p+up*(np.maximum(g[:,0],0)-(np.linalg.norm(p,axis=-1)-R)+.5)[:,None]; lit=np.ones(len(p)); q=np.maximum(2.,.002*T[ok])
    for _ in range(60): a,h=read(L,base+q[:,None]*S); lit=np.where(a<h[:,0],0,lit); q*=1.16
    s=sea[ok]; m=np.maximum(n@S,0)*lit; c=g[:,1:4]*(m[:,None]*np.array([3.2,2.8,2.2])+np.array([.35,.45,.6])*(.6+.4*(n*up).sum(-1))[:,None]); dd=d[ok]; b=np.array([.05,.13,.17]) if k=='home' else np.array([.10,.13,.09]); fr=.02+.98*(1-np.clip(-(dd*up).sum(-1),0,1))**5; wat=b*.7+fr[:,None]*sky; shal=np.exp(np.minimum(g[:,0],0)/2.5)[:,None]; wat=wat*(1-.6*shal)+g[:,1:4]*.6*shal; c=np.where(s[:,None],wat,c); far=np.exp(-T[ok]/6e4)[:,None]; col[ok]=c*far+sky*(1-far)
    im=Image.fromarray((255*np.clip(1-np.exp(-1.6*col),0,1)**(1/2.2)).astype('uint8').reshape(H,W,3)); x=ImageDraw.Draw(im); x.text((12,8),f'{k}: heights and colours alone, no sky or waves',fill='white',font=font,stroke_width=2,stroke_fill='black'); im.save(f'out/{k}-view.jpg',quality=90)
def maps(k):
    L=load(k); ims=[]
    for j,a in L[1:4]:
        h=np.maximum(a[...,0],-60); T=R/32/2**j['level']; gx=np.gradient(h,axis=1)/T; gy=np.gradient(h,axis=0)/T; sh=np.clip((1-.7*gx-.7*gy)/np.sqrt(1+gx**2+gy**2),0,2)[...,None]; c=a[...,1:4]*sh*1.4; w=(a[...,0]<0)[...,None]; q=np.exp(np.minimum(a[...,0],0)/8)[...,None]; c=np.where(w,np.array([.03,.10,.16])+q*np.array([.05,.35,.35]),c); im=Image.fromarray((255*np.clip(c,0,1)**(1/2.2)).astype('uint8')).resize((640,640),Image.LANCZOS); ImageDraw.Draw(im).text((10,6),f'{k}, {T:.0f} m a node',fill='white',font=font,stroke_width=2,stroke_fill='black'); ims.append(im)
    o=Image.new('RGB',(1920,640)); [o.paste(x,(640*i,0)) for i,x in enumerate(ims)]; o.save(f'out/{k}-maps.jpg',quality=88)
import os
for name,LEVELS in (('old-squares',(17,16,13,11)),('three-metres',(16,13,11))):
    view('home-young'); os.rename('out/home-young-view.jpg',f'out/young-{name}.jpg')
