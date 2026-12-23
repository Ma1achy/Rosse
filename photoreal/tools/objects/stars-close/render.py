"""A physical camera for the reference star: rays from a position, one linear exposure, telescope diffraction."""
import multiprocessing, os
import numpy as np
from core import *
from star import Star
import corona as co


class Camera:
    """Position and target in stellar radii, inertial frame. fov is the full width in radians."""

    def __init__(self, eye, target=(0, 0, 0), fov=0.5, width=1000, height=None, up=(0, 0, 1)):
        self.w, self.h = width, height or width
        self.eye = np.asarray(eye, float); f = unit(np.asarray(target, float) - self.eye)
        r = unit(np.cross(f, np.asarray(up, float))); u = np.cross(r, f)
        self.pix = 2 * np.tan(fov / 2) / width
        x = (np.arange(self.w) + 0.5 - self.w / 2) * self.pix; y = -(np.arange(self.h) + 0.5 - self.h / 2) * self.pix
        X, Y = np.meshgrid(x, y)
        self.d = unit(f + X[..., None] * r + Y[..., None] * u); self.f = f


def spin(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1], v[..., 2]], -1)


_job = None


def _part(i):
    fn, flat, n = _job
    return np.asarray(fn(flat[i:i + n], slice(i, i + n)))


def rows(fn, d, chunk=20000):
    """Evaluate fn over rays in chunks, on STARS_PROCS processes (default 1)."""
    global _job
    flat = d.reshape(-1, 3); starts = range(0, len(flat), chunk); procs = int(os.environ.get('STARS_PROCS', 1))
    _job = (fn, flat, chunk)
    if procs > 1 and len(starts) > 1:
        with multiprocessing.get_context('fork').Pool(procs) as pool: parts = pool.map(_part, starts, 1)
    else: parts = [_part(i) for i in starts]
    return np.concatenate(parts).reshape(d.shape[:-1] + parts[0].shape[1:])


class View:
    """Ray hits for one camera. All later layers reuse them. The body frame turns with the star."""

    def __init__(self, star, cam, t_days):
        self.star, self.cam, self.t = star, cam, t_days
        a = -star.omega * DAY * t_days
        a = np.remainder(a, 2 * np.pi)
        self.o, self.d = spin(cam.eye, a), spin(cam.d, a)
        self.hit = rows(lambda d, s: star.shape.hit(self.o, d), self.d)
        self.on = np.isfinite(self.hit)

    def surface(self, band, detail=True):
        st = self.star; out = np.zeros(self.on.shape + ((3,) if band == 'rgb' else ()))
        if not np.any(self.on): return out
        st.at(self.t); hit = self.hit[self.on]
        def shade(d, s):
            t = hit[s]; p = self.o + t[:, None] * d
            mu = np.maximum(np.sum(st.shape.normal(p) * -d, -1), 0.05)
            return st.radiance(band, p, -d, self.t, t * self.cam.pix / np.sqrt(mu), detail)
        out[self.on] = rows(shade, self.d[self.on])
        return out

    def smooth_disc(self, band):
        """Antialiased edge coverage from the signed angular distance to the limb (spheres only)."""
        c = float(np.linalg.norm(self.o)); lim = np.sqrt(np.maximum(1 - 1 / c**2, 0))
        cosang = -np.sum(self.d * unit(self.o), -1); ang = np.arccos(np.clip(cosang, -1, 1))
        return np.clip((np.arccos(lim) - ang) / self.cam.pix + 0.5, 0, 1)

    def disc_with_coverage(self, band):
        """The disc as it is drawn in the blend zone: smooth intensity times edge coverage, a sphere only. The intensity
        is averaged over each pixel's share of the disc with 4 x 4 sub-rays."""
        st = self.star; c = -self.o; dist = np.linalg.norm(c); c = c / dist; out = 0.0
        e1 = unit(np.cross(c, [0.1, 0.2, 0.97])); e2 = np.cross(e1, c); f = spin(self.cam.f, np.remainder(-st.omega * DAY * self.t, 2 * np.pi))
        for i in range(4):
            for j in range(4):
                d = unit(self.d + self.cam.pix * ((i - 1.5) / 4 * e1 + (j - 1.5) / 4 * e2))
                rho2 = (dist**2 * np.maximum(1 - (d @ c)**2, 0)) / (1 - 1 / dist**2 * 0)
                mu = np.sqrt(np.maximum(1 - rho2, 0)); on = rho2 < 1
                out = out + np.where(on, st.table(band, np.full(mu.shape, st.t0), np.maximum(mu, 0.02)), 0) / 16
        return out

    def layer(self, fn):
        self.star.at(self.t)['field'].sheet(np.array([[2.5, 0, 0]]))              # bake the shared map before forking
        return rows(lambda d, s: fn(self.o, d, np.where(self.on.ravel()[s], self.hit.ravel()[s], np.inf)), self.d)

    def k_corona(self, **k): return self.layer(lambda o, d, t: co.k_corona(self.star, o, d, t, self.t, **k))
    def loops(self, band, **k):
        k.setdefault('footprint', float(np.linalg.norm(self.o) - 1) * self.cam.pix)
        return self.layer(lambda o, d, t: co.loops(self.star, o, d, t, self.t, band, **k))
    def hot(self, band): return self.layer(lambda o, d, t: co.hot_corona(self.star, o, d, t, self.t, band))
    def spicules(self):
        dist = float(np.linalg.norm(self.o))
        return self.layer(lambda o, d, t: co.spicules(self.star, o, d, t, self.t, dist * self.cam.pix, spin(np.array([0, 0, 1.0]), 0)))
    def prominences(self): return self.layer(lambda o, d, t: co.prominences(self.star, o, d, t, self.t))

    def mean_disc(self, band='rgb'):
        """Disc intensity with no pattern, averaged over the disc: the unit in which corona layers are given."""
        mu = np.sqrt((np.arange(64) + 0.5) / 64)
        return self.star.table(band, np.full(64, self.star.t0), mu).mean(0)

    def h_alpha(self):
        """H-alpha line-core picture in units of the continuum: chromosphere on the disc, spicules and prominences."""
        st = self.star
        base = self.surface('R'); base = base / st.table('R', np.array([st.t0]), np.array([1.0]))[0]
        disc = np.where(self.on, 0.16 + 0.10 * base, 0)
        p = self.o + np.where(self.on, self.hit, 0)[..., None] * self.d
        if np.any(self.on):
            n = unit(p[self.on]); f = st.at(self.t)['field']; b = f.inner(n * 1.003); br = np.sum(b * n, -1)
            bh = np.linalg.norm(b - br[:, None] * n, axis=-1)
            _, fac = st.temperature(p[self.on], self.t, float(np.min(self.hit)) * self.cam.pix)
            # Fibrils follow the horizontal field: noise stretched along it.
            h = unit(b - br[:, None] * n); s = np.cross(n, h); L = 0.006
            q = np.stack([np.sum(n * s, -1) / L * 2.6, np.sum(n * h, -1) / L * 0.22, n[..., 2] / L * 0.0], -1)
            fib = fbm(n / 0.012, st.seed + 3, 3) * 0.6
            plage = smoothstep(20, 400, np.abs(br))
            disc[self.on] *= (1 + 0.28 * fib) * (1 + 0.75 * plage * (0.75 + 0.6 * fib) + 0.2 * fac)
        tau = self.prominences(); s_line = 0.055
        limb = self.spicules() * ~self.on
        return (disc + limb) * np.exp(-tau) + s_line * -np.expm1(-tau) * np.where(self.on, 0.6, 1.3)


# ---- detector ----------------------------------------------------------------------------------------------------------
def pupil_psf(n, core_px, spider=4, obstruction=0.3, wavelengths=(1.0,)):
    """Fraunhofer point-spread function: |FFT(pupil)|^2, as the renderer's telescope model. core_px is lambda/D in pixels."""
    out = np.zeros((n, n))
    for wl in wavelengths:
        x = (np.arange(n) - n / 2) * core_px * wl / n * 2                       # pupil coordinate, radius 1
        X, Y = np.meshgrid(x, x); r = np.hypot(X, Y)
        pup = ((r < 1) & (r > obstruction)).astype(float)
        for k in range(spider):
            a = np.pi * 2 * k / spider + np.pi / 4
            along, across = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a)
            pup[(along > 0) & (np.abs(across) < 0.018)] = 0
        f = np.abs(np.fft.fftshift(np.fft.fft2(pup)))**2
        out += f / f.sum()
    return out / len(wavelengths)


def convolve(img, psf):
    """Light-conserving convolution on a padded grid."""
    h, w = img.shape[:2]; n = psf.shape[0]; H, W = h + n, w + n
    k = np.zeros((H, W)); k[:n, :n] = psf; k = np.roll(k, (-(n // 2), -(n // 2)), (0, 1)); K = np.fft.rfft2(k)
    ch = img[..., None] if img.ndim == 2 else img
    out = np.stack([np.fft.irfft2(np.fft.rfft2(ch[..., c], (H, W)) * K, (H, W))[:h, :w] for c in range(ch.shape[-1])], -1)
    return out[..., 0] if img.ndim == 2 else out


def develop(img, white, gamma=2.2, shoulder=True):
    """Linear light to display. white is the radiance that reaches full scale. The shoulder keeps hue near white."""
    x = np.maximum(np.nan_to_num(img), 0) / white
    if x.ndim == 2: x = np.repeat(x[..., None], 3, -1)
    if shoulder:
        m = np.maximum(x.max(-1, keepdims=True), 1e-12); y = np.where(m < 0.7, m, 0.7 + 0.3 * -np.expm1(-(m - 0.7) / 0.3))
        x = x / m * y
        x = x + (1 - x) * np.clip((m - 1.5) / 25, 0, 0.9)                       # very bright light bleaches
    return np.clip(x, 0, 1)**(1 / gamma)


MAPS = {'171': (1.0, 0.82, 0.35), '193': (0.95, 0.72, 0.42), '211': (0.85, 0.55, 0.95), '304': (1.0, 0.42, 0.22), '94': (0.4, 0.95, 0.6),
        'xray': (0.55, 0.78, 1.0), 'ha': (1.0, 0.30, 0.16), 'ir': (1.0, 0.62, 0.30), 'uv': (0.62, 0.55, 1.0), 'radio': (1.0, 0.55, 0.25)}


def tint(img, white, name, gamma=2.4):
    """False colour for bands the eye cannot see; brightness is the data."""
    v = np.clip(np.maximum(img, 0) / white, 0, None); v = np.where(v < 0.6, v, 0.6 + 0.4 * -np.expm1(-(v - 0.6) / 0.4))**(1 / gamma)
    c = np.array(MAPS[name]); return np.clip(v[..., None]**(0.45 / np.maximum(c, 0.2)), 0, 1)


def save(path, arr, label=None, quality=92):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
    if label:
        dr = ImageDraw.Draw(im); font = ImageFont.load_default(size=max(16, im.width // 60))
        dr.multiline_text((14, 12), label, fill=(235, 235, 235), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(path, quality=quality) if path.endswith('.jpg') else im.save(path)
