"""blurs.py: how far today's stars and marched light are from P, and G's. Star: share of its light in the wrong place. Dust light: rms error of the blur alone on k^-3 light, in % of that light's own rms. Worst band."""
import json,numpy as np,methods as M,solve as S; from compare import KD,ALL,cached,D
def one(P,X,n=256):
    """P against P blurred further by X (half-pixel lattice), pixels' own sampling left out"""
    f=np.fft.fftfreq(n)*2; W=(np.hypot(f[:,None],f)**2+(1/64)**2)**-1.5; W[0,0]=0; x=np.fft.fft2(S.embed(X,n)); st=[];li=[]
    for p in P: p=np.fft.fft2(S.embed(p/p.sum(),n)); d=p*(x-1); st.append(.5*np.abs(np.fft.ifft2(d).real).sum()); li.append(np.sqrt((W*np.abs(d)**2).sum()/W.sum()))
    return 100*max(st),100*max(li)
def cell(first,q=4):
    b=np.ones(q)/q; k=np.convolve(b,np.convolve(b,b))
    if first: z=np.zeros(2*q+1); z[[0,q,2*q]]=.25,.5,.25; k=np.convolve(k,z)
    k=np.convolve(k,[.5,.5]) if len(k)%2==0 else k; return np.outer(k,k)
if __name__=='__main__':
    print('| spread | FWHM, px (red, green, blue) | today, star | today, dust light moving | held | G, star | G, dust light |\n|---|---|--:|--:|--:|--:|--:|'); fw={f"{r['name']}-{r['z']:g}":r['fwhm'] for r in json.load(open(KD+'kernels.json'))['rows']}
    for n in ALL:
        P=S.load(KD+n+'.f32'); sg,B,st,li=cached(f'{D}/tab/spot-{n}.pkl',lambda:M.spot(P)); print(f"| {n} | {', '.join('%.1f'%v for v in fw[n])} | {one(P,M.spline())[0]:.1f}% | {one(P,cell(True))[1]:.1f}% | {one(P,cell(False))[1]:.1f}% | {100*max(st):.1f}% | {100*max(li):.1f}% |",flush=True)
