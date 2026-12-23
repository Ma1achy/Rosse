"""python3 test_matched.py: the solver against limits that are known."""
import unittest,numpy as np,solve as S,methods as M
from table import solve_table
from export import pack
M.BLUE=np.random.default_rng(0).permutation(4096).reshape(64,64)
G=lambda s:np.stack([S.gaussian(s,40)]*3)
class T(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.t=solve_table(G(1.4),2,sweeps=2)
    def lib(s,f,h=48,w=64):
        y,x=np.mgrid[:2*h,:2*w]*.5; L=np.repeat(f(y,x)[...,None],3,-1); return M.Lib(L,np.stack([L]*2))
    def test_one_ray_a_cell(s): self=s; t=s.t; self.assertTrue((t['x']>=0).all() and (t['x']<4).all() and t['x'].shape==(16,8,8))
    def test_weights_sum(s): np.testing.assert_allclose(s.t['w'].sum(-1),1,atol=1e-9); np.testing.assert_allclose(s.t['wr'].sum((0,-1)),1,atol=1e-9); s.assertGreaterEqual(s.t['w'].min(),0)
    def test_flat_light_is_exact(s):
        l=s.lib(lambda y,x:0*x+3.); m=M.G(G(1.4),2,s.t,M.nonneg(G(1.4),M.spline()))
        for n,I in M.still(m,l,(1,2,16)).items(): np.testing.assert_allclose(I,3,rtol=1e-6)
    def test_wave_loses_what_the_spread_takes(s):
        """a wave of 16 px keeps exp(-2 pi^2 sigma^2 / 256) of its height, held; a lone frame smooths a little more (its weights allow for noise in the rays)"""
        q=lambda y,x:1+.5*np.cos(2*np.pi*x/16); l=s.lib(q); m=M.G(G(1.4),2,s.t,M.nonneg(G(1.4),M.spline())); x=np.arange(64)+.5; c=np.cos(2*np.pi*x/16); want=.5*np.exp(-2*np.pi**2*1.4**2/256)
        for n,tol in ((1,.09),(16,.01)): I=M.still(m,l,(n,))[n][16:32,16:48,0]; s.assertAlmostEqual(2*((I-1)*c[16:48]).mean(),want,delta=tol*.5)
    def test_finish_of_gaussians(s):
        """variances subtract: sigma^2 of B = 1.4^2 - 1/3"""
        B=M.nonneg(G(1.4),M.spline())[0]; r=B.shape[0]//2; x=np.arange(-r,r+1); s.assertAlmostEqual((B.sum(0)*x*x).sum(),1.96-1/3,delta=.02); s.assertGreaterEqual(B.min(),0)
    def test_solved_beats_random(s):
        """the solved places leave less pattern in the passband of P than places at random"""
        k=S.potential(G(1.4),32); r=np.random.default_rng(0)
        def e(x,y): a=np.zeros((32,32)); j,i=np.mgrid[:8,:8]; np.add.at(a,(4*j+y,4*i+x),1); return (np.fft.irfft2(np.fft.rfft2(a)*np.fft.rfft2(k),(32,32))*a).sum()
        s.assertLess(np.mean([e(s.t['x'][f],s.t['y'][f]) for f in range(16)]),np.mean([e(*r.integers(0,4,(2,8,8))) for _ in range(200)]))
    def test_packed_size(s): s.assertEqual(len(pack(s.t)),16*256*36+16*256*4+2048)
if __name__=='__main__': unittest.main()
