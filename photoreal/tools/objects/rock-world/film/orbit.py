"""The planet from orbit: python3 orbit.py OUT.png [w=1600 h=1000 ss=2]. Nothing of the ground is seen: the dark dust that makes the night below is also all there is above.
A squashed ball (6 h day, 2 g: 3 % wider at its middle), a deck of ash and haze combed into narrow bands by the fast spin, plumes sheared out from the vents of fire, a thin clear air above it,
light of a 4300 K star, and the ring of aurora its strong field makes. Winds are a law of latitude, not a simulation (approximate)."""
import sys, numpy as np
from PIL import Image
F = np.float32
def h3(i, j, k, s):
    h = (i.astype(np.uint32) * np.uint32(0x8da6b343)) ^ (j.astype(np.uint32) * np.uint32(0xd8163841)) ^ (k.astype(np.uint32) * np.uint32(0xcb1ab31f)) ^ np.uint32(s * 7919 + 13)
    h = (h ^ (h >> np.uint32(15))) * np.uint32(0x2c1b3c6d); h = (h ^ (h >> np.uint32(12))) * np.uint32(0x297a2d39); return ((h ^ (h >> np.uint32(15))) & np.uint32(0xffffff)).astype(F) / F(8388608) - F(1)
def noise(x, y, z, s=0):
    i, j, k = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32), np.floor(z).astype(np.int32); a, b, c = x - i, y - j, z - k; a, b, c = (t * t * t * (t * (t * 6 - 15) + 10) for t in (a, b, c)); o = 0
    for u in (0, 1):
        for v in (0, 1):
            for w in (0, 1): o = o + h3(i + u, j + v, k + w, s) * (a if u else 1 - a) * (b if v else 1 - b) * (c if w else 1 - c)
    return o.astype(F)
def fbm(x, y, z, n, s=0):
    o, a = 0, F(.5)
    for i in range(n): o = o + a * noise(x, y, z, s + i); x, y, z = x * F(2.03) + 5, y * F(2.03) + 3, z * F(2.03) + 1; a = a * F(.55)
    return o
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
SPOTS = [(-.35, .15, .9), (.22, -.5, 1.2), (.55, .6, .7), (-.62, -.9, .8), (.05, 1.1, 1.0), (-.12, -1.25, .6)]
def deck(p):
    """Tone, height and paleness of the deck at places on the unit ball."""
    x, y, z = p; lat = np.arcsin(np.clip(z, -1, 1)); wind = np.sin(lat * 19 + .8 * np.sin(lat * 7)) * np.sqrt(np.maximum(np.cos(lat), 0))
    turn = .30 * wind; c, s = np.cos(turn), np.sin(turn); X, Y = x * c - y * s, x * s + y * c                          # the shear of the bands draws everything out along them
    w0 = fbm(x * 1.1, y * 1.1, z * 2.0, 3, 7); w1 = fbm(X * 2.6, Y * 2.6, z * 7, 4, 11); w2 = fbm(X * 6 + w1, Y * 6, z * 17 + w1, 4, 23); la = lat + .045 * w1 + .020 * w2
    band = .5 + (.5 + .35 * w0) * np.sin(la * 19 + 1.3 * np.sin(la * 5.3) + .5); fine = fbm(X * 9 + 1.3 * w2, Y * 9 + 1.3 * w1, z * 46 + 2 * w2, 6, 31); curl = fbm(X * 22 + 3 * fine, Y * 22 + 3 * w2, z * 40 + 3 * fine, 3, 47)
    ash = np.zeros_like(x)
    for a, o, m in SPOTS:                                                                                            # plumes: broad at their head, long down the wind
        d = np.arctan2(y, x) - o; d = (d + np.pi) % (2 * np.pi) - np.pi; dl = la - a; along = d * np.sign(np.sin(a * 19 + .8 * np.sin(a * 7)) + 1e-3); width = .035 + .06 * np.sqrt(np.maximum(along, 0)); ash += m * np.exp(-(dl / width) ** 2) * step(-.05, .02, along) * np.exp(-np.maximum(along, 0) / .7) * (.75 + .9 * fine + .7 * curl)
    hgt = .55 * band + .8 * fine + .2 * curl + .5 * ash; return band, fine, curl, np.clip(ash, 0, 1.3), hgt, lat
def main():
    out = sys.argv[1]; kv = {k: int(v) for k, v in (x.split('=') for x in sys.argv[2:])}; w, h, ss = kv.get('w', 1600), kv.get('h', 1000), kv.get('ss', 2); W, H = w * ss, h * ss; img = np.zeros((h, w, 3), F)
    tilt = np.radians(24); up = np.array([np.sin(tilt) * .9, .36, np.cos(tilt)]); up /= np.linalg.norm(up); e1 = np.cross([0, 1, 0], up); e1 /= np.linalg.norm(e1); e2 = np.cross(up, e1); R = np.stack([e1, e2, up]).astype(F); sun = np.array([-.80, .33, .30]); sun = (sun / np.linalg.norm(sun)).astype(F); q = F(1 / .97)
    # camera looks along -y (y toward it); the ball stands a little to the right
    rad = .80 * H / 2; cx, cy = .545 * W, .52 * H; star = np.array([1.0, .80, .58]); r = np.random.default_rng(4); sky = np.zeros((h, w, 3), F)
    n = 2600 * w * h // 1600000; sx, sy = r.random(n) * w, r.random(n) * h; m = 10 ** (-r.exponential(.52, n)) * 1.0; T = r.normal(0, 1, n); m = np.minimum(.004 / (1 - r.random(n)) ** .9, 6)
    for X, Y, M, t in zip(sx, sy, m, T):
        i, j = int(X), int(Y); c = np.array([1 + .16 * t, 1, 1 - .20 * t]).clip(.4, 1.7) * M
        for dj in range(-2, 3):
            for di in range(-2, 3):
                if 0 <= i + di < w and 0 <= j + dj < h: g = np.exp(-((i + di + .5 - X) ** 2 + (j + dj + .5 - Y) ** 2) / .75); sky[j + dj, i + di] += c * g
    B = 40 * ss
    for y0 in range(0, H, B):
        yy, xx = np.mgrid[y0:min(H, y0 + B), 0:W].astype(F); X, Z = (xx + .5 - cx) / rad, -(yy + .5 - cy) / rad; row = np.zeros(X.shape + (3,), F); cover = np.zeros(X.shape, F)
        # squashed along its own axis: work where the ball is round
        def solve(k):
            o = np.stack([X, np.zeros_like(X), Z], -1) @ R.T; d = (np.array([0, 1, 0], F) @ R.T).astype(F); s = np.array([1, 1, q], F) / k; o = o * s; d = d * s; a = d @ d; b = o @ d; c = (o * o).sum(-1) - 1; D = b * b - a * c; return o, d, (-b + np.sqrt(np.maximum(D, 0))) / a, D > 0, np.maximum(0, 1 - np.sqrt(np.maximum(c + 1 - b * b / a, 0)))
        o, d, t, hit, _ = solve(1.0)
        if hit.any():
            p = (o + d * t[..., None])[hit]; band, fine, curl, ash, hgt, lat = deck(p.T); nrm = p * np.array([1, 1, q], F); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); S = R @ sun; V = R @ np.array([0, 1, 0], F)
            e = F(.010); T1 = np.cross(np.array([0, 0, 1], F), nrm); T1 /= np.linalg.norm(T1, axis=1, keepdims=True) + 1e-6; T2 = np.cross(nrm, T1); hx = (deck((p + T1 * e).T)[4] - hgt) / e; hy = (deck((p + T2 * e).T)[4] - hgt) / e; rel = F(.0016); nn = nrm - rel * (T1 * hx[:, None] + T2 * hy[:, None]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
            mu0, mu, flat = nn @ S, np.maximum(nrm @ V, .02), nrm @ S; tone = .055 + .085 * band + .13 * fine + .07 * curl; tone = .03 + .04 * np.log1p(np.exp((tone - .03) / .04))[:, None] * np.array([1.0, .86, .70]); pale = np.clip(.5 * step(.75, 1.25, np.abs(lat) + .1 * fine) + .5 * step(.15, 1.1, band * .6 + fine), 0, 1)[:, None]; tone = tone * (1 - .5 * pale) + .5 * pale * np.array([.40, .36, .315]); tone = tone * (1 - .72 * np.clip(ash, 0, 1)[:, None]) + .72 * np.clip(ash, 0, 1)[:, None] * np.array([.055, .045, .04])
            lit = np.maximum(mu0, 0) * step(-.10, .10, flat); glow = .035 * np.exp(np.minimum(flat, 0) / .05) * step(-.3, .05, flat); I = tone * ((2 * lit * mu0.clip(0) ** .0) / (np.maximum(mu0, 0) + mu + .25) * 1.15 + glow)[:, None] * star
            # clear air above the deck: some 2 bar, scattering 1/l^4, thicker toward the rim
            tau = np.array([.020, .032, .064]) * 1.6; ll = 1 - np.exp(-tau / mu[:, None]); I = I * (1 - ll) + ll * star * np.clip(flat + .10, 0, 1)[:, None] * .34
            # aurora: a ring where the field lines of 5 to 7 radii come down, in curtains, light of broken CO2 and O: green 558 nm and violet, faint
            ax = np.array([.17, -.10, .98], F); ax /= np.linalg.norm(ax); ml = np.degrees(np.arcsin(np.clip(np.abs(p @ ax), 0, 1))); lo = np.arctan2(p[:, 1], p[:, 0]); a1 = noise(np.cos(lo) * 5, np.sin(lo) * 5, p[:, 2] * 3, 91); a2 = noise(np.cos(lo) * 46, np.sin(lo) * 46, p[:, 2] * 5, 92); ring = np.exp(-((ml - 66.5 - 1.6 * a1) / (.50 + .4 * np.abs(a1))) ** 2) * (.55 + .6 * a2).clip(.05) + .22 * np.exp(-((ml - 68 - 2.4 * a1) / 2.4) ** 2); I = I + (.012 * ring * (.6 + .8 * a1).clip(.12) / np.maximum(mu, .15))[:, None] * np.array([.35, 1.0, .75])
            row[hit] = I; cover[hit] = 1
        rr = np.sqrt((((np.stack([X, np.zeros_like(X), Z], -1) @ R.T) - 0) ** 2).sum(-1)); out_ = ~hit; edge = np.exp(-np.maximum(rr - (1 - .03 * ((np.stack([X, np.zeros_like(X), Z], -1) @ R.T)[..., 2] / np.maximum(rr, 1e-3)) ** 2), 0) / .0028) * out_; side = np.clip((np.stack([X, np.zeros_like(X), Z], -1) @ sun) / np.maximum(rr, 1e-3) + .12, 0, 1); row += (edge * side)[..., None] * star * np.array([.10, .14, .22]) * .8
        hh = row.shape[0] // ss; img[y0 // ss:y0 // ss + hh] += row[:hh * ss].reshape(hh, ss, w, ss, 3).mean((1, 3)); cv = cover.reshape(hh, ss, w, ss).mean((1, 3)); img[y0 // ss:y0 // ss + hh] += sky[y0 // ss:y0 // ss + hh] * (1 - cv)[..., None]
    np.save(out.replace('.png', '.npy'), img.astype(np.float16)); sys.path.insert(0, __file__.rsplit('/', 1)[0]); from develop import blur, film, srgb, image
    s = w / 1600; g = img * .955 + blur(img, 3 * s) * .025 + blur(img, 24 * s) * .012 + blur(img, 90 * s) * .008; image(srgb(film(g * 3.4))).save(out); print(out, 'done')
if __name__ == '__main__': main()
