"""Everything above the photosphere: white-light corona, hot loops, H-alpha shell, prominences, flares, ejections,
winds and dust shells. All are integrals along a ray that stops at the star.

Exact: the static chord integral of a power-law density; loop strands lie on the field of their own bipole.
Approximate: scattering without limb darkening, uniform temperature along a loop (scaling law), all placements.
Units: stellar radii along the ray, cgs inside the emissivities.
"""
import numpy as np
from core import *
from field import euler

# EUV and X-ray pass bands as a Gaussian in log T: centre, width, peak response relative to the 193 A one.
HOT = {'304': (4.75, 0.18, 6.0), '171': (5.90, 0.13, 3.0), '193': (6.18, 0.13, 1.0), '211': (6.28, 0.12, 0.5),
       '94': (6.85, 0.15, 0.05), 'xray': (6.75, 0.42, 0.25)}
BAUMBACH = ((2.99e8, 16.0), (1.55e8, 6.0), (0.036e8, 1.5))       # electrons per cm^3 at r = 1


def response(band, t):
    c, w, a = HOT[band]
    return a * np.exp(-0.5 * ((np.log10(np.maximum(t, 1e3)) - c) / w)**2)


def ray_steps(o, d, t_hit, reach, n, u=0.5):
    """Sample points along rays inside a sphere of radius reach. Free rays are sampled densest near closest approach,
    rays that end on the star densest just above it. Returns points, ds, mask."""
    b = np.sum(o * d, -1); perp = o - b[..., None] * d; h = np.linalg.norm(perp, axis=-1)
    far = np.sqrt(np.maximum(reach**2 - h**2, 0)); core = np.maximum(h, 1.0) * 0.6
    x = np.linspace(-1, 1, n + 1); a = np.arcsinh(far / core)
    free = core[..., None] * np.sinh(a[..., None] * x) - b[..., None]
    hit = np.isfinite(t_hit); th = np.where(hit, t_hit, 0.0)
    span = np.maximum(th - np.maximum(-b - far, 0), 1e-9); y = np.linspace(1, 0, n + 1); c = 0.01
    ends = th[..., None] - c * np.expm1(np.log1p(span / c)[..., None] * y)
    edges = np.where(hit[..., None], ends, free)
    t = edges[..., :-1] * (1 - u) + edges[..., 1:] * u
    return o[..., None, :] + t[..., None] * d[..., None, :], np.diff(edges, axis=-1), t > 0


def dilution(r):
    return 0.5 * (1 - np.sqrt(np.maximum(1 - 1 / np.maximum(r, 1)**2, 0)))


def chord_column(h, k):
    """Integral of r^-k along a full chord at impact distance h > 1."""
    from math import gamma
    return np.sqrt(np.pi) * gamma((k - 1) / 2) / gamma(k / 2) * h**(1 - k)


def electron_density(star, p, now, structure=True):
    """Electrons per cm^3. Radial law of the solar corona, scaled with X-ray flux, folded on the streamer belt."""
    r = np.maximum(np.linalg.norm(p, axis=-1), 1.0)
    n = sum(a * r**-k for a, k in BAUMBACH) * np.sqrt(np.clip(star.fx / 2.7e4, 1e-3, 1e4))
    if structure:
        s = now['field'].sheet(p)
        pole = np.clip(np.abs(p[..., 2]) / r, 0, 1)
        belt = np.exp(-(s / (0.22 + 0.25 * smoothstep(3.0, 1.0, r)))**2)
        plume = 1 + 1.2 * (1 - belt) * fbm(unit(p) * 22, star.seed + 71, 2)
        close = smoothstep(2.6, 1.1, r)
        n = n * (0.22 * plume + 3.0 * belt * (0.6 + 0.4 * close) + 0.35 * close)
    return n


def k_corona(star, o, d, t_hit, t_days, reach=12.0, n=64, structure=True):
    """Sunlight scattered by free electrons, in units of the mean disc intensity (grey: the colour of the star)."""
    now = star.at(t_days)
    p, ds, ok = ray_steps(o, d, t_hit, reach, n)
    r = np.maximum(np.linalg.norm(p, axis=-1), 1.0)
    ne = electron_density(star, p, now, structure)
    c2 = (np.sum(p * d[..., None, :], -1) / r)**2
    beam = np.sqrt(np.maximum(1 - 1 / r**2, 0))
    phase = (1 - beam) + beam * 0.75 * (1 + c2)
    return np.sum(np.where(ok, SIGMA_T * ne * dilution(r) * phase * ds, 0), -1) * star.rcm


def f_corona(rho):
    """Sunlight on interplanetary dust, over mean disc intensity. Solar system value; other systems scale with their dust."""
    return 2.2e-9 * (np.maximum(rho, 1) / 4)**-2.25


def loop_state(star, pair, alpha, sep):
    """Pressure, temperature and density of the loops on one flux surface of a bipole (cgs), by the scaling law."""
    a = np.clip(-alpha, 1e-3, 1.999)
    height = 0.5 * sep * np.sqrt(np.maximum(4 / a**2 - 1, 0))              # apex above the pole-to-pole axis
    half = np.maximum(0.5 * np.pi * 0.5 * (0.5 * sep + height), 0.004) * star.rcm
    f_h = 1.2e7 * star.heat * (pair.peak / 3000) * np.minimum(sep / np.maximum(height + 0.3 * sep, 1e-4), 3.0) * 0.5
    e = f_h / half
    pr = (e * half**(5 / 6) / 9.8e4)**(6 / 7)
    t = 1400 * (pr * half)**(1 / 3)
    return t, pr / (2 * KB * t), height, half


def loops(star, o, d, t_hit, t_days, band, n=120, detail=True, footprint=0.0):
    """Emission of magnetic loops along rays: sum over bipoles of n_e^2 G(T). Relative units, same for all bands."""
    now = star.at(t_days); out = np.zeros(d.shape[:-1])
    for k, pair in enumerate(now['pairs']):
        sep = np.linalg.norm(pair.plus - pair.minus); mid = 0.5 * (pair.plus + pair.minus)
        reach = 3.0 * sep
        oc = o - mid; b = np.sum(oc * d, -1); h2 = reach**2 - np.sum((oc - b[..., None] * d)**2, -1)
        near = (h2 > 0) & (-b + np.sqrt(np.maximum(h2, 0)) > 0)
        if not np.any(near): continue
        s = np.sqrt(h2[near]); t0, t1 = np.maximum(-b[near] - s, 0), np.minimum(-b[near] + s, t_hit[near])
        dt = np.maximum(t1 - t0, 0) / n
        oo = np.broadcast_to(o, d.shape)[near]; dd = d[near]
        acc = np.zeros(dt.shape)
        for lo in range(0, n, 40):
            u = np.arange(lo, min(lo + 40, n)) + 0.5
            t = t0[:, None] + u * dt[:, None]
            p = oo[:, None] + t[..., None] * dd[:, None]
            r = np.linalg.norm(p, axis=-1)
            al, be, _ = euler(pair, p)
            temp, ne, height, half = loop_state(star, pair, al, sep)
            env = np.exp(-(height / (1.5 * sep))**2)
            live = (env > 2e-3) & (r > 1.0015) & (dt[:, None] > 0)
            if not np.any(live): continue
            al, be, temp, ne, env, r = al[live], be[live], temp[live], ne[live], env[live], r[live]
            fill = 0.33
            if detail:
                # Strands: cells in the two labels of a field line. Each has its own heating and its own clock.
                la = np.log(np.clip(-al, 1e-3, 2)) * 14.0; lb = (be / (2 * np.pi) + 0.5) * 44.0
                clock = t_days / 0.08; j = np.floor(clock); f = clock - j
                q = np.stack([la, lb, 0 * la + 0.5], -1)
                def strand(slot):
                    return value_noise(q, star.seed + pair.uid + int(slot) * 31) + 0.6 * value_noise(q * 2.7, star.seed + pair.uid + int(slot) * 31)
                v = strand(j) * np.sqrt(1 - f) + strand(j + 1) * np.sqrt(f)
                step = np.maximum(footprint, 0.6 * np.broadcast_to(dt[:, None], live.shape)[live])
                blur = np.exp(-(step / (0.07 * (height[live] + 0.12 * sep)))**2)          # strands finer than the ray step fade to their mean
                heat = np.exp(1.5 * v - 0.4)**blur; fill = blur * smoothstep(-0.15, 0.65, v) + (1 - blur) * 0.33
                patch = value_noise(np.stack([la * 0.16, lb * 0.12, 0 * la + 0.5], -1), star.seed + pair.uid + 5)      # uneven arcades
                fill = fill * np.exp(1.6 * patch)
                # Strands are heated in bursts and cool through the bands, so one flux surface holds many temperatures.
                cool = np.exp(1.5 * value_noise(q * 0.9 + np.array([31.7, 31.7, t_days % 4096 / 0.4]), star.seed + pair.uid + 7) - 0.45)**blur
                temp = temp * cool; ne = ne * heat**(4 / 7)
            hp = 5.0e9 * (temp / 1e6) * (GSUN / 10**star.logg) / star.rcm         # pressure falls with height
            ne = ne * np.exp(-0.5 * np.maximum(r - 1, 0) / hp)
            g = response(band, temp)
            if band in ('171', '304'):                                            # thin cool feet of hot loops
                g = g + 0.35 * np.exp(-((r - 1.0) / 0.012)**2) * response(band, np.minimum(temp, 0.8e6)) * (temp > 0.9e6)
            hold = np.zeros(live.shape); hold[live] = (ne / 1e9)**2 * g * fill * env
            acc += hold.sum(-1) * dt
        out[near] += acc
    return out


def hot_corona(star, o, d, t_hit, t_days, band, n=48):
    """The diffuse hot corona in the same units as loops()."""
    p, ds, ok = ray_steps(o, d, t_hit, 3.0, n)
    p = np.where(ok[..., None], p, 1.5); r = np.maximum(np.linalg.norm(p, axis=-1), 1.0)
    now = star.at(t_days); sh = now['field'].sheet(p)
    n0 = sum(a * r**-k for a, k in BAUMBACH) * np.sqrt(np.clip(star.fx / 2.7e4, 1e-3, 1e4))
    ne = n0 * (0.25 + 0.75 * np.exp(-(sh / 0.5)**2)) * (1 + 0.35 * fbm(p * 5, star.seed + 72, 3))     # holes are dark
    return np.sum(np.where(ok & (r > 1.001), (ne / 1e9)**2 * ds, 0), -1) * response(band, np.array(max(star.t_corona, 8e5))) * 0.6


def spicules(star, o, d, t_hit, t_days, pixel, view_up=np.array([0, 0, 1.0])):
    """H-alpha shell at the limb, in units of the disc continuum. Thousands of jets seen edge-on, drawn as overlapping
    layers of cells in position angle. Heights scale with the pressure scale height."""
    b = np.sum(o * d, -1); perp = o - b[..., None] * d; h = np.linalg.norm(perp, axis=-1)
    hp = 1.8e7 * (star.teff / TSUN) * (GSUN / 10**star.logg) / star.rcm        # low-atmosphere scale height
    top = 38 * hp                                                            # solar: about 6-7 Mm
    axis = unit(-np.asarray(o, float)); side = unit(np.cross(axis, view_up)); up = np.cross(side, axis)     # one frame for all rays
    ang = np.arctan2(np.sum(perp * up, -1), np.sum(perp * side, -1))
    z = h - 1; out = np.zeros(h.shape); limb = (z > -0.2 * top) & (z < 3 * top) & (b < 0)            # closest approach ahead of the eye
    if not np.any(limb): return out
    zz, aa = np.maximum(z[limb], 0) / top, ang[limb]
    width = max(0.09 * top, 0.75 * pixel); m = max(int(2 * np.pi / width), 8)
    acc = np.exp(-(zz / 0.32)**2) * 1.2                                       # the unresolved base
    for layer in range(7):
        lean = (float(rand(star.seed, 9, layer)) - 0.5) * 0.9 * top
        x = (aa + lean * zz) / (2 * np.pi) * m + 0.37 * layer; i = np.floor(x); f = x - i - 0.5
        slot = np.floor(t_days * 288 + rand(star.seed, layer, 3)); ph = (t_days * 288 + rand(star.seed, layer, 3)) - slot
        u = rand(star.seed + 17 * layer, i.astype(np.int64) % m, int(slot))
        ht = (0.35 + 1.3 * u**2) * np.sin(np.pi * ph)
        acc = acc + 0.5 * np.exp(-(f / 0.22)**2) * smoothstep(ht, 0.6 * ht, zz) * (u > 0.35)
    ahead = -b[limb] / np.sqrt(max(float(np.max(np.sum(o * o, -1))) - 1, 1e-9))              # 1 at the horizon
    out[limb] = 0.12 * (1 - np.exp(-acc)) * smoothstep(0.55, 0.95, ahead)
    return out


def prominence_list(star, t_days):
    """Cool sheets standing over the lines where the field changes sign: one beside each large bipole."""
    out = []
    for k, p in enumerate(star.at(t_days)['pairs']):
        if rand(star.seed, 61, p.uid) < 0.45: continue
        mid = unit(p.plus + p.minus); ax = unit(p.plus - p.minus); along = np.cross(mid, ax)
        sep = np.linalg.norm(p.plus - p.minus)
        grow = float(smoothstep(0, 0.2, p.age / p.life) * smoothstep(1, 0.85, p.age / p.life)) + 1e-3
        out.append((mid, ax, along, min(1.4 * sep + 0.05, 0.5) * grow, min(0.45 * sep + 0.03, 0.16) * grow, star.seed + p.uid))
    return out


def prominences(star, o, d, t_hit, t_days, footprint=0.0):
    """Optical depth and source function (over disc intensity in the line) of prominences: they absorb on the disc and
    glow beyond the limb by scattering the star's own light."""
    tau = np.zeros(d.shape[:-1])
    for mid, ax, along, length, height, sd in prominence_list(star, t_days):
        # The sheet stands in the plane through (radial, along); a slow bend keeps it from being flat.
        den = np.sum(d * ax, -1); t = -np.sum(o * ax, -1) / np.where(np.abs(den) < 1e-3, 1e-3, den)
        for _ in range(3):
            p = o + t[..., None] * d
            x = np.sum(p * along, -1)
            bend = 0.16 * length * np.sin(5.0 * x / length + sd)
            t = t - (np.sum(p * ax, -1) - bend) / np.where(np.abs(den) < 0.05, 0.05, den)
        p = o + t[..., None] * d; r = np.linalg.norm(p, axis=-1); x = np.sum(p * along, -1); z = r - 1
        ok = (t > 0) & (t < t_hit + 1e-6) & (np.abs(x) < length / 2) & (z > 0) & (z < height * 1.3) & (np.sum(p * mid, -1) > 0)
        if not np.any(ok): continue
        xx, zz = x[ok] / height, z[ok] / height
        u = 2 * x[ok] / length                                                    # -1 to 1 along the sheet
        one = lambda f, sa: value_noise(np.stack([xx * f + 0.31 * sd, 0 * xx + 0.5, 0 * xx + 0.5], -1), sa)
        top = np.sqrt(np.maximum(1 - u * u, 0)) * (0.62 + 0.45 * one(1.3, sd + 8) + 0.22 * one(5.0, sd + 9))
        foot = 0.55 * np.abs(np.sin(np.pi * (xx * 0.9 + 0.35 * one(0.8, sd + 10) + 0.37)))    # open arches between the legs
        q = np.stack([xx * 15 + 1.5 * np.sin(2.2 * zz + sd), zz * 1.7, np.full(xx.shape, 0.5)], -1)
        th = np.exp(1.7 * fbm(q, sd + 5, 4) + 0.9 * value_noise(q * np.array([0.25, 1.2, 1]), sd + 6) - 0.55)
        prof = smoothstep(1.0, 0.45, zz / np.maximum(top, 1e-3)) * smoothstep(-0.25, 0.10, zz - foot * smoothstep(1.0, 0.6, np.abs(u)))
        prof = prof * smoothstep(1.0, 0.75, np.abs(u))
        lean = np.minimum(1 / np.maximum(np.abs(den[ok]), 0.12), 8)
        tau[ok] += 1.1 * th * prof * lean**0.7
    return tau


def flare_template(x):
    """White-light curve against time since peak over the half-peak width (Davenport et al. 2014)."""
    x = np.asarray(x, float)
    rise = 1 + 1.94053 * x - 0.175084 * x**2 - 2.24588 * x**3 - 1.12498 * x**4
    fall = 0.689008 * np.exp(-1.60053 * np.maximum(x, 0)) + 0.302963 * np.exp(-0.278318 * np.maximum(x, 0))
    return np.where((x > -1) & (x <= 0), rise, np.where(x > 0, fall, 0.0))


def flares(star, t0, t1):
    """Flares between two times: (peak time d, energy erg, half-width d). Power law of index -1.8 up to the magnetic
    energy of the largest spot; the rate follows the X-ray output, so quiet stars rarely flare."""
    if star.spot_cover <= 0: return []
    e_min = 1e30; frac = 0.3                                                  # flare light over X-ray light; gives an active M dwarf ~18 a day
    amax = max([p.area for p in star.at(t0)['pairs']] + [1e-5])
    e_max = min(0.1 * SPOT_B2 * (amax * 4 * np.pi * star.rcm**2)**1.5, 1e37)
    a = 1.8
    mean = (1 - a) / (2 - a) * (e_max**(2 - a) - e_min**(2 - a)) / (e_max**(1 - a) - e_min**(1 - a))
    rate = min(frac * star.lx * DAY / mean, 400.0)
    out = []
    for slot in range(int(np.floor(t0)), int(np.floor(t1)) + 1):
        n = rate + np.sqrt(rate) * 1.2 * (2 * float(rand(star.seed, 301, slot)) - 1)
        for i in range(int(n + float(rand(star.seed, 302, slot)))):
            u, v = float(rand(star.seed, 303, slot, i)), float(rand(star.seed, 304, slot, i))
            e = (e_min**(1 - a) + v * (e_max**(1 - a) - e_min**(1 - a)))**(1 / (1 - a))
            t = slot + u
            if t0 <= t < t1: out.append((t, e, 3.0 / 1440 * (e / 1e33)**0.39))
    return out


SPOT_B2 = 3000.0**2 / (8 * np.pi)


def flare_flux(star, t_days, times):
    """Extra white light over the star's own, bolometric, for 9000-10,000 K flare light."""
    out = np.zeros(len(times))
    for t, e, w in flares(star, times[0] - 1, times[-1] + 1):
        area = 1.82 * w * DAY                                                 # integral of the template, half-widths
        out += e / area * flare_template((np.asarray(times) - t) / w) / (star.lum * LSUN)
    return out


def ejection(star, o, d, t_hit, front, direction, half_angle=0.5, n=96, mass=5e15):
    """Three-part mass ejection in scattered light: a bright front, an empty cavity and a bright core.
    front is the distance of the leading edge in stellar radii; mass in grams. Units of mean disc intensity."""
    direction = unit(np.asarray(direction, float))
    rad = front * np.sin(half_angle) / (1 + np.sin(half_angle)); cen = direction * (front - rad)
    c = cen - o; near = np.linalg.norm(c - np.sum(c * d, -1)[..., None] * d, axis=-1) < 1.25 * rad      # only rays that meet it
    out = np.zeros(d.shape[:-1])
    if not np.any(near): return out
    d, t_hit = d[near], np.broadcast_to(t_hit, near.shape)[near]
    p, ds, ok = ray_steps(o, d, t_hit, front * 1.15, n)
    r = np.linalg.norm(p, axis=-1); x = (p - cen); q = np.linalg.norm(x, axis=-1) / rad
    rough = 1 + 0.9 * fbm(unit(x) * 3.5, star.seed + 91, 4)
    ahead = np.sum(x * direction, -1) / rad
    shell = np.exp(-((q - 0.95) / 0.07)**2) * smoothstep(-0.9, 0.3, ahead) * rough
    core = 2.2 * np.exp(-(np.linalg.norm(x + 0.45 * rad * direction, axis=-1) / (0.30 * rad))**2) * np.maximum(1 + 1.8 * fbm(p / rad * 7, star.seed + 92, 4), 0)
    volume = 4 * np.pi * rad**3 * (0.95**2 * 0.07 * 1.77 * 0.65 + 0.33 * 0.30**3 * 1.33 * 2.2)
    ne0 = mass / (1.17 * MP) / (volume * star.rcm**3)
    out[near] = np.sum(np.where(ok, SIGMA_T * ne0 * (shell + core) * dilution(r) * ds, 0), -1) * star.rcm
    return out


# ---- extended envelopes ------------------------------------------------------------------------------------------------
def mass_loss(star):
    """Msun per year and terminal speed (km/s) by kind. Sources in stars-close.md, section 5."""
    L, M, R, T = star.lum, star.state.mass, star.radius, star.teff
    k = star.kind; z = 10**star.feh
    if k == 'wolf_rayet': return 10**(-13.6 + 1.63 * np.log10(L)) * z**0.85, 2000.0             # pure helium surface
    if k == 'lbv': return 10**(-4.0) * (L / 1e6)**1.2, 250.0
    if k in ('agb', 'red_supergiant'):
        pp = 10**(-2.07 - 0.9 * np.log10(M) + 1.94 * np.log10(R))
        vw = 10**(-11.4 + 0.0125 * min(pp - 100 * max(M - 2.5, 0), 800)) if k == 'agb' else 1.5e-6 * (L / 1e5)**1.7
        return min(max(vw, 2e-13 * L * R / M), 1.36e-9 * L), 12.0 if k == 'agb' else 20.0
    vesc = 617.7 * np.sqrt(M / R)
    if T > 25000:
        return 10**(-6.697 + 2.194 * np.log10(L / 1e5) - 1.313 * np.log10(M / 30) - 1.226 * np.log10(1.3) + 0.933 * np.log10(T / 4e4)
                    - 10.92 * np.log10(T / 4e4)**2 + 0.85 * np.log10(z)), 2.6 * vesc
    if T > 12500:
        return 10**(-6.688 + 2.210 * np.log10(L / 1e5) - 1.339 * np.log10(M / 30) - 1.601 * np.log10(0.65) + 1.07 * np.log10(T / 2e4)
                    + 0.85 * np.log10(z)), 1.3 * vesc
    if star.logg < 3: return 4e-13 * 0.477 * L * R / M, 40.0
    return 2e-14 * (star.fx / 2.7e4)**0.8 * R**2, 400.0


def wind_photosphere(star, o, d, um, clump=0.35, n=90, reach=60.0, t_days=0.0):
    """Hot dense wind (Wolf-Rayet, luminous blue variable): I_nu in cgs through a grey extended atmosphere.
    T(r) from Lucy 1971. Opacity: electron scattering counted as absorption of the grey field, plus free-free."""
    md, v = mass_loss(star); md *= MSUN / YR; v *= 1e5
    kes = 0.2 if star.kind == 'wolf_rayet' else 0.32
    r0 = 1.0
    vel = lambda r: v * (0.01 + 0.99 * (1 - r0 / np.maximum(r, r0 * 1.0001)))
    b = np.sum(o * d, -1); h = np.linalg.norm(o - b[..., None] * d, axis=-1)
    s = np.sqrt(np.maximum(1 - h * h, 0)); t_hit = np.where(h < 1, -b - s, np.inf)
    p, ds, ok = ray_steps(o, d, t_hit, reach, n)
    r = np.maximum(np.linalg.norm(p, axis=-1), 1.0002)
    rho = md / (4 * np.pi * (r * star.rcm)**2 * vel(r))
    # Clumps ride out with the wind: hashed in (direction, ln r - v t / r), so they stretch as they move.
    if clump:
        q = np.concatenate([unit(p) * 9, (np.log(r) * 6 - t_days * DAY * v / star.rcm * 0.02)[..., None]], -1)
        rho_c = rho.copy(); thick = ok & (rho * kes * ds * star.rcm > 2e-5)
        rho_c[thick] *= np.exp(clump * 2.4 * fbm(q[thick][:, :3] + q[thick][:, 3:] * np.array([0.3, 0.5, 0.8]), star.seed + 51, 3) - 2.4 * clump**2 / 6)
    else: rho_c = rho
    x = np.geomspace(1.0002, reach, 400); rx = md / (4 * np.pi * (x * star.rcm)**2 * vel(x))
    tx = np.concatenate([np.cumsum((0.5 * (kes * rx[1:] / x[1:]**2 + kes * rx[:-1] / x[:-1]**2) * np.diff(x))[::-1])[::-1], [0]]) * star.rcm
    ts = star.teff
    temp = lambda r: ts * (0.5 * (2 * dilution(r) + 1.5 * np.interp(r, x, tx)))**0.25
    T = np.maximum(temp(r), 0.12 * ts if star.kind == 'wolf_rayet' else 3000)
    ne = rho_c / (2.0 * MP if star.kind == 'wolf_rayet' else 1.17 * MP); out = []
    for w in np.atleast_1d(um):
        nu = C / (w * 1e-4)
        kff = 3.692e8 * T**-0.5 * nu**-3 * ne * ne * (4 if star.kind == 'wolf_rayet' else 1) * -np.expm1(-H * nu / (KB * T))
        dtau = np.where(ok, (rho_c * kes + kff) * ds * star.rcm, 0); tau = np.cumsum(dtau, -1) - dtau
        i = np.sum(np.exp(-np.minimum(tau, 700)) * -np.expm1(-dtau) * planck_nu(nu, T), -1)      # grey source function B(T)
        base = planck_nu(nu, ts * (0.5 * (1 + 1.5 * tx[0] + 1.0))**0.25)
        out.append(i + np.where(h < 1, np.exp(-np.minimum(tau[..., -1] + dtau[..., -1], 700)) * base, 0))
    return out[0] if np.ndim(um) == 0 else np.stack(out, -1)


def dust_shell(star, o, d, t_hit, um, star_i, t_days=0.0, tau_v=None, carbon=False, reach=60.0, n=110, companion=True):
    """Dusty outflow of a cool giant: extinction, scattered starlight and thermal light. star_i is the stellar intensity
    on the rays (0 off the disc). Returns I_nu. T(r) = T* (R/2r)^(2/(4+p)); grains form where T falls to 1100-1500 K."""
    p = 1.0; tc = 1500.0 if carbon else 1100.0
    rin = 0.5 * (star.teff / tc)**((4 + p) / 2)
    md, v = mass_loss(star)
    if tau_v is None:
        tau_v = 3.0e3 * (0.005 if not carbon else 0.003) * md * MSUN / YR / (4 * np.pi * v * 1e5 * rin * star.rcm)
    pts, ds, ok = ray_steps(o, d, t_hit, reach, n)
    r = np.maximum(np.linalg.norm(pts, axis=-1), 1.0)
    dens = np.where(r > rin, (rin / r)**2 / rin, 0) * smoothstep(rin * 0.97, rin * 1.12, r) * smoothstep(reach, 0.45 * reach, r)     # the picture's edge, not physics
    # Shells from pulsation and a spiral from a companion, both frozen into the outflow.
    n1 = unit(pts); lon = np.arctan2(n1[..., 1], n1[..., 0]); lat = np.abs(n1[..., 2])
    shift = t_days * DAY * v * 1e5 / star.rcm
    if companion:
        phase = (r - shift) / 9.0 - lon / (2 * np.pi)
        f = phase - np.floor(phase)
        dens = dens * (0.55 + 1.9 * np.exp(-((f - 0.5) / 0.13)**2) * (1 - 0.55 * lat**2))
    q = n1 * 3.2 + np.log(r)[..., None] * np.array([0.7, 1.3, 0.4])
    some = ok & (dens * ds * tau_v > 1e-5); dens[some] *= np.exp(1.5 * fbm(q[some], star.seed + 81, 3) - 0.18)
    T = star.teff * (0.5 / r)**(2 / (4 + p)); out = []
    for k, w in enumerate(np.atleast_1d(um)):
        kap = (0.55 / w)**1.3 if w < 7 or carbon else 0.18 * np.exp(-0.5 * ((w - 9.8) / 1.2)**2) + 0.03
        albedo = 0.55 if w < 1 else 0.4 * (1 / w)**2 if w < 5 else 0.0
        dt = np.where(ok, dens * ds, 0) * tau_v * kap; tau = np.cumsum(dt, -1) - dt
        src = (1 - albedo) * planck_nu(C / (w * 1e-4), T) + albedo * dilution(r) * atm_i(star, w) * np.exp(-tau_v * kap * np.maximum(1 - rin / r, 0))
        disc = star_i[..., k] if np.ndim(star_i) else star_i
        out.append(np.sum(np.exp(-tau) * -np.expm1(-dt) * src, -1) + disc * np.exp(-(tau[..., -1] + dt[..., -1])))
    return out[0] if np.ndim(um) == 0 else np.stack(out, -1)


def atm_i(star, um):
    from atmosphere import atmosphere
    return float(atmosphere(round(star.teff, 1), round(float(np.clip(star.logg, -0.5, 9)), 2), round(star.feh, 2)).flux_at(um)) / np.pi

