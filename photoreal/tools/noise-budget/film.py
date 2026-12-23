"""film.py <films.json from films.ts> <out.json>: grain against march noise for every film.
Everything is put in relative exposure at the emulsion (d ln H), at the film's own metered grey, one stop under and two stops over.
march after the lens and film scatter = one-ray spectrum x scatter transfer; grain = rms(D) x kernel / slope of the curve."""
import sys
from nb import *
def film(x,ramp,n=80):
    c=np.array(x['cfg'],'f8').reshape(-1,4); pitch=c[0,2]; hd=c[16:273,:3]; rms=c[9,:3]; rad=int(c[787,0]); w=c[788:788+rad*rad+1,0]; mono,refl=c[10,1]>0,c[10,0]>0; rev=c[14,0]>0
    ker=np.zeros((2*rad+1,)*2)
    for y in range(-rad,rad+1):
        for q in range(-rad,rad+1):
            if q*q+y*y<=rad*rad: ker[y+rad,q+rad]=w[q*q+y*y]
    G=np.abs(np.fft.fft2(np.pad(ker,((0,n-2*rad-1),)*2 if n>2*rad+1 else 0),(n,n)))**2 # power per pixel of unit rms at 48 um
    # metered grey: 12.5 cd s/m2 per ISO 100 -> H = .8/ISO lx s at the film speed point times 10 (18 % card, ANSI): middle of the curve in log H
    iso=c[4,0]; grey=np.log10(8./iso); corr=c[465,1]; out=[]
    for stop in (-3,0,2):
        lh=grey+np.log10(max(corr,1e-9) if corr!=1 else 1)+stop*.30103; i=np.clip((lh+5)*32,1,254); a=int(i); D=hd[a]+(hd[a+1]-hd[a])*(i-a); slope=np.abs(hd[min(a+3,256)]-hd[max(a-3,0)])/(6/32) # dD / dlog10 H
        net=D if (refl or rev) else D-c[11,:3]; u=np.clip(net*64,0,127.99).astype(int); s=ramp[2*u] if mono else ramp[2*u+1]; r=s*rms*1e-3
        if c[14,3]>0: r=np.array([c[530+int(np.clip(D[k]*64,0,255))][k] for k in range(3)])
        out.append((D,slope,r))
    f=np.fft.fftfreq(n); k2=f[:,None]**2+f[None]**2; sig=187.39/c[7,:3]/pitch; T=np.exp(-4*np.pi**2*k2[None]*sig[:,None,None]**2) # |scatter transfer|^2, Gaussian of the film MTF50 (film.wgsl spread)
    core=.788*T**.5+.212*np.exp(-2*np.pi**2*k2[None]*(3.0333*sig[:,None,None])**2)
    return pitch,G,out,core**2,refl,mono
def spectra(t,n=80,P=8,g=8):
    """Relative error spectrum (green, power per frequency bin, summing to the variance) of one frame in a film view: raw and through the tent; median block."""
    from table import pick,coarse,trim
    c=Cap(t); b,m=march(c,pick(c,coarse(c)),[f'p{j},x=.12,j={j}' for j in range(P)]); w=np.outer(np.hanning(n),np.hanning(n)); w/=np.sqrt((w**2).mean()); A=[]
    for x in m:
        f=x[...,2].astype('f8'); mu=f.mean(2,keepdims=True); e,_=trim((f-mu)*np.sqrt(P/(P-1))/mu.mean()); q=[]
        for h in (up,rebuild): r=np.moveaxis(h(e),2,0)[:,g:-g,g:-g]; q.append((np.abs(np.fft.fft2(r*w,axes=(1,2))/n**2)**2).mean(0))
        A.append(q)
    A=np.array(A); o=np.argsort(A[:,1].sum((1,2))); return A[o[len(o)//2]],float(np.sqrt(A[:,1].sum((1,2)).max()))
if __name__=='__main__':
    J=json.load(open(sys.argv[1])); ramp=np.array(J['grains']); V=('sun','disc','face','edge'); S={}
    for v in V:
        for k in ('film35','filmsx70','filmimax'):
            if os.path.exists(f'{D}/{v}_{k}.txt'): S[v,k]=spectra(f'{v}_{k}')
    out=[]
    for x in J['films']:
        p,G,o,T,refl,mono=film(x,ramp); k='filmsx70' if refl else 'filmimax' if 40<p<50 else 'film35'; n=80; q=o[1]; dl=2.302585*q[2][1]/max(q[1][1],1e-3); grain=G*dl*dl/n**2; N=int(np.clip(np.ceil(8*np.sqrt(x['iso']/100)),8,64)); r=dict(name=x['name'],id=x['id'],iso=x['iso'],pitch=p,grain=float(np.sqrt(grain.sum())),stack=N,mono=bool(mono),reflection=bool(refl),views={})
        f=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n))); low=(f>0)&(f<.06)
        for v in V:
            if (v,k) not in S: continue
            a=S[v,k][0]*T[1]; r['views'][v]=dict(raw=float(np.sqrt(a[0].sum())),tent=float(np.sqrt(a[1].sum())),ratio_raw=float(a[0].sum()/grain.sum()),ratio=float(a[1].sum()/grain.sum()),lowf=float(a[1][low].sum()/grain[low].sum()))
        out.append(r)
    json.dump(out,open(sys.argv[2],'w'),indent=0)
    for r in out:
        if r['id'] in ('portra','cinestill','ektar','trix','velvia_50','tmax_p3200','tech_pan','instant','instax_mini','fp3000b','imax_500t_50','imax_50d_50','imax_doublex_50'): print(f"{r['id']:16s} {r['pitch']:6.1f} um/px grain {100*r['grain']:5.1f}% stack {r['stack']:2d} |",' | '.join(f"{v} {100*q['tent']:.1f}% R {q['ratio']:.2g} raw {q['ratio_raw']:.2g} lowf {q['lowf']:.2g}" for v,q in r['views'].items()))
