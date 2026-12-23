"""pack.py <dump dir> <replay out dir> <tag>: smaller formats for the march's buffers and textures.
Bytes at 3024 x 1890 and the error, measured on a captured scene (replay.ts with PLANES=1, one frame)."""
import json, sys
import numpy as np

dump, rep, tag = sys.argv[1:4]
meta = json.load(open(f'{dump}/{tag}.meta.json'))['tex']
raw = lambda n, t: np.fromfile(f"{dump}/{tag}.{'0.froxel' if n == 'froxel' else n}", t)
MB = 1e6
HALF = 1512 * 945  # march texels
W, H = map(int, open(f'{rep}/{tag}.size').read().split())
f16 = lambda x: x.astype('f2').astype('f4')
np.seterr(over='ignore')

def line(name, before, after, note):
    print(f'{name:44s} {before / MB:7.1f} -> {after / MB:6.1f} MB  {note}')

# ---- outputs of the march
T = np.fromfile(f'{rep}/{tag}.f32.f32', 'f4').reshape(-1, 4)
K = np.concatenate([np.fromfile(f'{rep}/{tag}.f32.{n}', 'f4').reshape(-1, 4) for n in ('ka', 'kb')], 1)
hit = T[:, 0] > 0
K, tau = K[hit], T[hit, 0]
rng = np.random.default_rng(1)

def depth_tau(k, t):
    """tile-radiative-raster.wgsl dv_tau on one texel: seven equal shares of tau between the knots."""
    a, b = k[:, :-1], k[:, 1:]
    return (np.clip((t[:, None] - a) / np.maximum(b - a, 1e-7), 0, 1)).mean(1) * tau
at = K[:, 0] + rng.random(len(K)) * (K[:, 7] - K[:, 0])  # a star somewhere in the dust
ref = np.exp(-depth_tau(K, at))
span = np.maximum(K[:, 7:] - K[:, :1], 0)
frac = lambda bits: K[:, :1] + np.round((K - K[:, :1]) / np.maximum(span, 1e-30) * (2 ** bits - 1)) / (2 ** bits - 1) * span
def star(k):
    d = np.abs(np.exp(-depth_tau(k, at)) - ref)
    return f'star transmittance error rms {np.sqrt((d ** 2).mean()):.1e} p99.9 {np.quantile(d, .999):.1e} max {d.max():.1e}'
print(f'{tag}: {len(T)} rays, {hit.sum()} with dust; depths {K.min():.3g}..{K.max():.3g}')
line('depth planes, 2 pairs: rgba16float', 4 * 16 * HALF, 4 * 8 * HALF, star(f16(K)))
line('depth planes: f32 ends + 6 x 16-bit fractions', 4 * 16 * HALF, 2 * 20 * HALF, star(frac(16)) + '  [needs an integer format and new readers]')
over = (np.abs(T) > 65504).any(1).mean()
rel = lambda s: np.abs(f16(T[:, 1:] * s) / np.maximum(T[:, 1:] * s, 1e-38) - 1)
line('tau + light, 1 pair: rgba16float', 2 * 16 * HALF, 2 * 8 * HALF, f'OVERFLOW in {100 * over:.1f}% of rays (light up to {T[:, 1:].max():.1e})' if over else f'light up to {T[:, 1:].max():.1e}, down to {T[:, 1:].min():.1e}: relative error max {rel(1).max():.1e}')
s = 2.0 ** -np.floor(np.log2(np.median(T[:, 1:])))
line('  the same, light scaled by one power of two', 2 * 16 * HALF, 2 * 8 * HALF, f'max/median {T[:, 1:].max() / np.median(T[:, 1:]):.1e}: finite {np.isfinite(f16(T[:, 1:] * s)).all()}, relative error max {rel(s).max():.1e}  [needs the scale at every reader]')
M = np.fromfile(f'{rep}/{tag}.f32.mom', 'f4').reshape(-1, 4)
line('emission depth (out_d): rg16float + weight', 16 * HALF, 8 * HALF, f'.w is zero; weight up to {M[:, 2].max():.1e}; depth error max {np.abs(f16(M[:, 0]) - M[:, 0]).max():.1e}')

# ---- scratch
tiles = 24000
line('tile scratch, 24 crossing depths: 16-bit', 778 * 4 * tiles, (778 - 384) * 4 * tiles, 'crossings become the depth knots above: same error (inferred)')

# ---- inputs
def tex(n):
    m = meta[n]; a = raw(n, 'f2').reshape(-1, 4 if m['format'] == 'rgba16float' else 1); w, h, d = m['dims'][0]
    return a, a[:w * h * d], m
star_all, star0, m = tex('star')
print('star map channel maxima', star0.max(0))
line('star map, 4 systems: two systems a texel', star_all.nbytes, star_all.nbytes / 2, f'exact: .zw hold {np.count_nonzero(star0[:, 2])} and {np.count_nonzero(star0[:, 3])} non-zero texels')
gas_all, gas0, m = tex('gas')
w, h, d = m['dims'][0]; aux = gas0.reshape(d, h, w, 4)[1::2]
print('gas columns max', gas0.reshape(d, h, w, 4)[::2].max((0, 1, 2)), 'aux min', aux.min((0, 1, 2)), 'max', aux.max((0, 1, 2)))
fro, f0, m = tex('froxel')
rgb = f0[:, :3].astype('f4'); nz = rgb.max(1) > 0
print(f'light froxel {rgb[nz].min():.1e}..{rgb.max():.1e}, .w non-zero {np.count_nonzero(f0[:, 3])}')
n = raw('nodes', 'u4').reshape(-1, 16); used = n[(n != 0).any(1)]
names = ['ix', 'iy', 'iz', 'level|parent', 'child', 'dust', 'star', 'light', 'prims', 'kappa', 'emis', 'curv', 'scale_dust', 'scale_star', 'stats', 'stars']
print('nodes', len(used), 'constant fields:', [names[i] for i in range(16) if len(np.unique(used[:, i])) == 1], '| cell', used[:, :3].astype('i4').min(), used[:, :3].astype('i4').max())
