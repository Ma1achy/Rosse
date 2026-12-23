"""The disc's own flow, run once per object: `Flow(seed)` holds looping maps of density and heat (see flow.cpp)."""
import ctypes as ct, os, subprocess, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def build(name):
    """Compile NAME.cpp when it or a header is newer than the library."""
    so = os.path.join(HERE, '_%s.so' % name); src = [os.path.join(d, f) for d in (HERE, os.path.join(HERE, '..', 'stars-look')) for f in os.listdir(d) if f.endswith('.h')] + [os.path.join(HERE, name + '.cpp')]
    if not os.path.exists(so) or any(os.path.getmtime(s) > os.path.getmtime(so) for s in src):
        tmp = '%s.%d' % (so, os.getpid()); subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-w', '-o', tmp, os.path.join(HERE, name + '.cpp')], check=True); os.replace(tmp, so)
    return ct.CDLL(so)


class Flow:
    """maps[frame, ln r, azimuth, (density, heat)], uint8: value = (byte - 112) / 28 standard deviations. One loop lasts `span` orbits at ln r = 0."""

    def __init__(self, seed=1, nu=160, np_=1024, frames=20, blend=5, span=1.6, spin_up=1.2, h=.055, stir=.22, cool=1.4, cache=True):
        key = 'flow_%s' % '_'.join('%g' % v for v in (seed, nu, np_, frames, blend, span, spin_up, h, stir, cool)); d = os.path.join(HERE, '.cache'); f = os.path.join(d, key + '.npz'); self.span, self.shape = span, (frames, nu, np_)
        if cache and os.path.exists(f): z = np.load(f); self.maps, self.stats = z['maps'], z['stats']; self.seconds = 0.; return
        s = time.time(); self.maps = np.zeros((frames, nu, np_, 2), np.uint8); self.stats = np.zeros(5, np.float32); D = ct.c_double
        build('flow').flow(nu, np_, frames, blend, D(span), D(spin_up), D(h), D(stir), D(cool), int(seed), self.maps.ctypes.data_as(ct.c_void_p), self.stats.ctypes.data_as(ct.c_void_p)); self.seconds = time.time() - s
        if cache: os.makedirs(d, exist_ok=True); np.savez(f + '.tmp.npz', maps=self.maps, stats=self.stats); os.replace(f + '.tmp.npz', f)
