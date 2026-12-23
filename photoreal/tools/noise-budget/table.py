"""table.py <out.json> <capture tag...>: march noise of one frame (one ray per 2 x 2 pixels, today's tent) after the telescope, against the camera's own noise.
Six 96 x 96 pixel blocks per view and mode, from the faint to the bright end of the lit frame; eight jitter frames each. Resumes from <out.json>."""
import sys, time
from nb import *
P=8; B=48
def trim(e,k=30):
    """Set aside errors beyond k robust sigma of their block: rare hits on unresolved bright sources. Returns the rest and the share of texels removed."""
    ax=tuple(range(e.ndim)) if e.ndim==3 else (0,1,2); s=1.4826*np.median(np.abs(e),axis=ax,keepdims=True); hit=np.abs(e)>k*np.maximum(s,1e-30); hit=hit if e.ndim==3 else np.repeat(hit.any(-1,keepdims=True),e.shape[-1],-1); return np.where(hit,0,e),float(hit.mean())
def coarse(c):
    """The optical image from one tile in eight (enough for the meter), and its flux per block."""
    b,m=march(c,[(0,y,c.W//2-c.W//2%16,2) for y in range(0,c.H//2-8,16)],['a,x=.12']); a=np.stack([x[:,:,0,1:4].mean(0) for x in m]).astype('f8') # rows of 16 texels
    a=a.reshape(a.shape[0],-1,16,3).mean(2); im=np.repeat(np.repeat(a,32,0),32,1); im=np.pad(im,((0,max(0,c.H-im.shape[0])),(0,max(0,c.W-im.shape[1])),(0,0)),'edge')[:c.H,:c.W]; return im
def pick(c,im):
    h,w=c.H//2//B,c.W//2//B; f=im[:h*2*B,:w*2*B].reshape(h,2*B,w,2*B,3).mean((1,3))@LU; v=np.sort(f.ravel()); lit=v[v>.003*v[-3]]; lit=lit if len(lit)>5 else v[-6:]; out=[]
    for q in (.15,.35,.55,.75,.9,.985):
        t=np.quantile(lit,q); d=np.abs(np.log(np.maximum(f,1e-30)/t)); 
        for i in np.argsort(d.ravel()):
            y,x=divmod(int(i),w)
            if (x*B,y*B) not in out: out.append((x*B,y*B)); break
    return [(x,y,B,B) for x,y in out]
def otf(psf,n,pitch):
    """|transfer|^2 of the point spread and of the detector pixel on an n x n grid, per band."""
    r=psf.shape[-1]//2; f=np.fft.fftfreq(n); a=np.exp(-2j*np.pi*np.outer(f,np.arange(-r,r+1))); H2=np.stack([np.abs(a@(p/p.sum())@a.T)**2 for p in psf]); s=np.sinc(f*max(pitch,1))**2; return H2,H2*np.outer(s,s) # n x n
def one(t):
    c=Cap(t); im=coarse(c); opt=blur(im,c.psf,'edge'); st=meter(c,opt); bl=pick(c,im); b,m=march(c,bl,[f'p{j},x=.12,j={j}' for j in range(P)]); g=8; n=2*B-2*g
    H2,Hp=otf(c.psf,n,c.pitch); w=np.outer(np.hanning(n),np.hanning(n)); w/=np.sqrt((w**2).mean()); rows=[]; mont=[]
    for x in m:
        f=x[...,1:4].astype('f8'); mu=f.mean(2); e=(f-mu[:,:,None])*np.sqrt(P/(P-1)); M=mu.mean((0,1)); full=(e**2).mean((0,1,2)); E=e; e,hit=trim(e); part=(e**2).mean((0,1,2))/np.maximum(full,1e-60); one=np.sqrt((e**2).mean((0,1,2)))
        r=np.stack([rebuild(e[:,:,j])[g:-g,g:-g] for j in range(P)]); F=np.fft.fft2(r*w[None,:,:,None],axes=(1,2))/n**2 # sum |F|^2 = variance
        S=np.stack([np.einsum('jyx,jyx->yx',F[...,i],F[...,i].conj()).real/P for i in range(3)]); v0,v1,vp=S.sum((1,2)),(S*H2).sum((1,2)),(S*Hp).sum((1,2))
        q=np.stack([up(e[:,:,j])[g:-g,g:-g] for j in range(P)]); F0=np.fft.fft2(q*w[None,:,:,None],axes=(1,2))/n**2; vr=np.array([(np.abs(F0[...,i])**2*Hp[i]).sum()/P for i in range(3)])
        X=[(np.einsum('jyx,jyx->yx',F[...,i],F[...,k].conj()).real/P*np.sqrt(Hp[i]*Hp[k])).sum() for i,k in ((0,1),(0,2),(1,2))]
        # Pixels where the whole error, rare hits included, stands out: over two local camera sigma after the telescope (one frame, no tent).
        K=np.sqrt(np.maximum(H2,0)); z=np.stack([np.fft.ifft2(np.fft.fft2(up(E[:,:,j])[g:-g,g:-g],axes=(0,1))*np.moveaxis(K,0,-1),axes=(0,1)).real for j in range(P)]); mb=np.fft.ifft2(np.fft.fft2(rebuild(mu)[g:-g,g:-g],axes=(0,1))*np.moveaxis(K,0,-1),axes=(0,1)).real
        vl,pl,_,_=camera_variance(c,st,mb); over=float((np.abs(z)>2*np.sqrt(vl)).any(-1).mean())
        V,p,ne,ke=camera_variance(c,st,M); psd=S*Hp*n*n # nMgy^2 px^2
        k=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n))); low=(k<.06)&(k>0)
        from proto import detector_power; rows.append(dict(budget=float((4*one**2/np.maximum(detector_power(c,st,M),1e-60)).max()),over=over,rare=hit,kept=part.tolist(),flux=M.tolist(),ray=(one/M).tolist(),rebuilt=(np.sqrt(v0)/M).tolist(),blurred=(np.sqrt(v1)/M).tolist(),march_e=(np.sqrt(vp)*ke).tolist(),camera_e=(np.sqrt(V)*ke).tolist(),electrons=ne.tolist(),
            raw_e=(np.sqrt(vr)*ke).tolist(),ratio=(vp/V).tolist(),ratio_raw=(vr/V).tolist(),lowf=[float(psd[i][low].mean()/(V[i]*p*p)) for i in range(3)],corr=[float(X[0]/np.sqrt(vp[0]*vp[1]+1e-60)),float(X[1]/np.sqrt(vp[0]*vp[2]+1e-60)),float(X[2]/np.sqrt(vp[1]*vp[2]+1e-60))]))
        mont.append((rebuild(mu),rebuild(mu+e[:,:,0])))
    J=lambda k:blur(np.concatenate([np.concatenate([mont[3*a+q][k] for q in range(3)],1) for a in range(2)]),c.psf if c.psf.shape[-1]<=33 else None)
    A,N=J(0),J(1); _,d0=camera(c,st,A,0,True); _,dm=camera(c,st,N,0,True); _,dc=camera(c,st,A,0); z=lambda a:[float(np.sqrt((((a-d0)*255)[g:2*B-g,2*B*q+g:2*B*(q+1)-g] if a2==0 else ((a-d0)*255)[2*B+g:4*B-g,2*B*q+g:2*B*(q+1)-g]).var((0,1)).mean())) for a2 in (0,1) for q in range(3)]
    shrink=0 if c.psf.shape[-1]<=33 else 1; lm,lc=z(dm),z(dc)
    if shrink: lm=[l*float(np.sqrt(np.mean(np.array(r['ratio'])*np.array(r['camera_e'])**2)/max(1e-60,np.mean((np.array(r['rebuilt'])*np.array(r['electrons']))**2)))) for l,r in zip(lm,rows)] # wide spreads: scale by the spectrum
    lev=[float((d0*255)[(0 if q<3 else 2*B)+g:(2*B if q<3 else 4*B)-g,2*B*(q%3)+g:2*B*(q%3+1)-g].mean()) for q in range(6)]
    return dict(tag=t,name=c.j['name'],pitch=float(c.pitch),fwhm=c.j['fwhm'],scale=c.j['pixelScaleArcsec'],state=st.tolist(),count=int(exposure(c,st)[2]),blocks=b,rows=rows,level=lev,march_level=lm,camera_level=lc)
if __name__=='__main__':
    o=sys.argv[1]; R=json.load(open(o)) if os.path.exists(o) else {}
    for t in sys.argv[2:]:
        if t in R: continue
        t0=time.time()
        try: R[t]=one(t)
        except Exception as e: print(t,'FAILED',repr(e)[:200],flush=True); continue
        r=R[t]; md=lambda k:np.median([np.mean(q[k]) for q in r['rows']]); json.dump(R,open(o+'.part','w')); os.replace(o+'.part',o)
        print(f"{t:9s} {r['name'][:34]:34s} pitch {r['pitch']:8.4f} fwhm {r['fwhm'][1]:6.2f} N {r['count']:4d} | e- {md('electrons'):9.3g} camera {md('camera_e'):9.3g} march {md('march_e'):9.3g} ratio {md('ratio'):9.3g} no tent {md('ratio_raw'):9.3g} low f {md('lowf'):9.3g} budget {np.median([q['budget'] for q in r['rows']]):9.3g} over {100*np.mean([q['over'] for q in r['rows']]):5.1f}% rare {100*np.mean([q['rare'] for q in r['rows']]):4.1f}% | levels march {np.median(r['march_level']):6.2f} camera {np.median(r['camera_level']):6.2f} | {time.time()-t0:.0f} s",flush=True)
