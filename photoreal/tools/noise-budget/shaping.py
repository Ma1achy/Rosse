"""shaping.py <capture tag...>: march error of one frame after Gaussian blurs of growing width, for the shipped blue-noise jitter and for white jitter.
Rare hits on unresolved bright sources (over 30 robust sigma) are set aside and counted.
Prints the relative error (median over blocks) and the effective number of independent rays it is worth, against the rays inside the blur's area."""
import sys, glob, shutil
from table import *
def white(t):
    u=t+'~white'
    if not os.path.exists(f'{D}/{u}.txt'):
        for f in glob.glob(f'{D}/{t}.*'):
            g=f.replace(t+'.',u+'.')
            if not os.path.exists(g): (shutil.copy if f.endswith('.blue') else os.link)(f,g)
        r=np.fromfile(f'{D}/{t}.blue','u2'); np.random.default_rng(1).permutation(r).tofile(f'{D}/{u}.blue')
    return u
P=8; W=(0,1,2,4,8,16)
if __name__=='__main__':
    for t in sys.argv[1:]:
        c=Cap(t); bl=pick(c,coarse(c)); bl=[(max(0,min(x-24,c.W//2-96)),max(0,min(y-24,c.H//2-96)),96,96) for x,y,_,_ in bl[1::2]]
        for u in (t,white(t)):
            b,m=march(Cap(u) if u==t else type('C',(),{'t':u}),bl,[f'p{j},x=.12,j={j}' for j in range(P)]); R=[]; tail=[]
            for x in m:
                f=x[...,1:4].astype('f8'); mu=f.mean(2,keepdims=True); e=(f-mu)[...,1]*np.sqrt(P/(P-1))/mu.mean((0,1,2))[1]; e,hit=trim(e); r0=e.std(); tail.append(hit); row=[]
                for w in W: # Gaussian of FWHM w render pixels, by transform (wrap-around)
                    n=2*e.shape[0]; F=np.fft.fft2(rebuild(e),axes=(0,1))/n**2; q=np.fft.fftfreq(n); k2=q[:,None]**2+q[None]**2; g=np.exp(-4*np.pi**2*k2*(w/2.3548)**2); row.append(np.sqrt((np.abs(F)**2*g[...,None]).sum()/P))
                R.append([r0]+row)
            R=np.array(R); med=np.median(R,0); eff=np.median((R[:,:1]/R[:,1:])**2,0); area=[np.pi*4*(w/2.3548)**2/4 for w in W]
            print(f"{u:16s} one ray {100*med[0]:6.1f}% | after blur FWHM {W} px: "+' '.join('%.3f%%'%(100*v) for v in med[1:])+' | worth rays '+' '.join('%.0f'%v for v in eff)+f' | set aside {100*np.median(tail):.2f}% of texels | rays under blur alone '+' '.join('%.1f'%a for a in area),flush=True)
