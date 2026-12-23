"""Camera step and map colouring, apart from the light. python3 develop.py <dir> <recipe> ...; recipes at the bottom.
Linear floats in, 8-bit full-colour PNG out. Exposure, glare and film curve are applied here and nowhere else."""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
EL = "H C N O Na Mg Al Si S Cl K Ca Ti Fe Ni Th U".split(); AGE, CF, RELIEF, MU0, MU, FRESH = 17, 18, 19, 20, 21, 22
FONT = next((p for p in ["/usr/share/fonts/opentype/inter/Inter-Medium.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"] if os.path.exists(p)), None)
font = lambda s: ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default()

def load(d, n):
    j = json.load(open(f"{d}/{n}.json")); a = np.fromfile(f"{d}/{n}.f32", np.float32).reshape(j["H"], j["W"], j["n"]); return a, j
def light(d, n):
    """Linear sRGB with a white plate in this sunlight at 1; and where the body is."""
    a, j = load(d, n); return a @ np.array(j["M"], np.float32).reshape(3, -1).T, a.sum(2) > 0
def stars(rgb, body, fov=20.0, seed=5):
    """A star field at true brightness against the sunlit ground: N(<m) = 5000 x 10^(0.5 (m - 6)) over the sky, sun at -26.74 (PRIOR)."""
    H, W = body.shape; r = np.random.default_rng(seed); px = np.radians(fov) / H; m1 = 9.5; n = r.poisson(5000 * 10 ** (0.5 * (m1 - 6)) * W * H * px * px / (4 * np.pi))
    m = m1 + 2 * np.log10(np.maximum(r.random(n), 1e-9)); f = 10 ** (-0.4 * (m + 26.74)) * np.pi / px ** 2; x, y = r.random(n) * (W - 4) + 2, r.random(n) * (H - 4) + 2; T = r.random(n)
    tint = np.stack([1.25 - 0.5 * T, np.ones(n), 0.65 + 0.7 * T], 1); o = np.zeros_like(rgb)
    for k in range(n):
        i, j = int(x[k]), int(y[k])
        for b in range(-2, 3):
            for a in range(-2, 3):
                u, v = i + a, j + b
                if 0 <= u < W and 0 <= v < H: o[v, u] += f[k] * tint[k] * np.exp(-((u + .5 - x[k]) ** 2 + (v + .5 - y[k]) ** 2) / 0.9) / (np.pi * 0.9)
    return rgb + o * (~body)[..., None]
def glare(rgb, share=0.045):
    """Lens: 4.5 % of the light goes into wings (1 + (r/a)^2)^-1.5 of three widths; total light kept (PRIOR shape)."""
    H, W, _ = rgb.shape; h, w = H * 3 // 2, W * 3 // 2; y = np.minimum(np.arange(h), h - np.arange(h))[:, None]; x = np.minimum(np.arange(w), w - np.arange(w))[None]; K = 0
    for a, s in [(2.2, .45), (14, .3), (90, .25)]: k = (1 + (x * x + y * y) / (a * W / 1600) ** 2) ** -1.5; K = K + s * k / k.sum()
    F = np.fft.rfft2(K); return np.stack([rgb[..., c] * (1 - share) + share * np.fft.irfft2(np.fft.rfft2(rgb[..., c], (h, w)) * F, (h, w))[:H, :W] for c in range(3)], 2).astype(np.float32)
def film(rgb, e):
    """Toe and long shoulder on each layer, layers slightly crossed, so highlights go to white and colour stays in the fall-off."""
    v = np.maximum(rgb * e, 0); m = v.mean(2, keepdims=True); v = (0.95 * v + 0.05 * m) * 0.82; v = v * (2.51 * v + 0.03) / (v * (2.43 * v + 0.59) + 0.14); return srgb(v)
def srgb(v):
    v = np.clip(v, 0, 1); s = np.where(v < .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055); h, w = s.shape[:2]; d = np.random.default_rng(1).random((h, w, 1)) - 0.5; return np.clip(s * 255 + d, 0, 255).round().astype(np.uint8)
Y = np.array([.2126, .7152, .0722], np.float32)
def expose(rgb, body, pct=95, to=0.5): return to / np.percentile((rgb @ Y)[body], pct)
def true(d, n, to=0.5, pct=95, sky=True, e=None):
    rgb, b = light(d, n); e = e or expose(rgb, b, pct, to); return film(glare(stars(rgb, b) if sky else rgb), e)
def mineral(d, n, power=5.0, to=0.5, pct=95):
    """Colour raised, brightness untouched: each pixel's ratio to the disc's mean colour goes to this power."""
    rgb, b = light(d, n); y = np.maximum(rgb @ Y, 1e-9); c = np.maximum(rgb, 1e-9) / y[..., None]; lit = b & (y > 0.08 * np.percentile(y[b], 95)); m = np.exp(np.log(c[lit]).mean(0)); g = (c / m) ** power; g /= np.maximum((g @ Y)[..., None], 1e-9)
    out = np.where(b[..., None], g * y[..., None], 0); return film(glare(stars(out.astype(np.float32), b)), expose(rgb, b, pct, to))
def ramp(name):
    """Colour scales with evenly rising lightness."""
    P = {"iron": ["#0d0a12", "#4a1030", "#9c2a2f", "#dd6a2c", "#f6b75a", "#fdf3c8"], "titanium": ["#0a0c18", "#182c63", "#1f5fa8", "#3fa0c4", "#97d6c8", "#f3fbdf"], "aluminium": ["#100d16", "#3b2563", "#74459b", "#b476b4", "#e5b3c4", "#fdf0ea"], "oxygen": ["#071311", "#0f3b3a", "#1f6e5f", "#5aa071", "#abcd8c", "#f6f7d3"], "thorium": ["#0f0b0c", "#4b1b14", "#8f3a12", "#cf7414", "#efb93d", "#fdf6bd"], "magnesium": ["#0b0f12", "#1f3a4d", "#3f6b6f", "#7a9a72", "#c5c47d", "#fbf6d6"], "silicon": ["#0e0e12", "#34364f", "#5f6484", "#9297ad", "#c6c8cf", "#f8f6ef"]}
    c = P[name]; c = np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in c]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
SCALE = {"Fe": "iron", "Ti": "titanium", "Al": "aluminium", "O": "oxygen", "Th": "thorium", "K": "thorium", "Mg": "magnesium", "Ca": "silicon", "Si": "silicon", "S": "thorium", "C": "silicon", "H": "titanium", "Na": "magnesium", "Cl": "oxygen"}
NAME = dict(Fe="Iron", Ti="Titanium", Al="Aluminium", O="Oxygen", Th="Thorium", K="Potassium", Mg="Magnesium", Ca="Calcium", Si="Silicon", S="Sulphur", C="Carbon", H="Hydrogen", Na="Sodium", Cl="Chlorine")
def paint(x, body, lo, hi, name, relief=None):
    c = ramp(name); t = np.clip((x - lo) / (hi - lo), 0, 1) * (len(c) - 1.0001); i = t.astype(int); f = (t - i)[..., None]; v = c[i] * (1 - f) + c[i + 1] * f
    if relief is not None: v = v * np.clip(relief, .5, 1.4)[..., None] ** 0.8
    return np.where(body[..., None], v, 0.0025)
def bar(im, lo, hi, name, unit, head, sub=""):
    """Title, then scale and a short note below the picture."""
    W, H = im.size; o = title(im, head, sub); d = ImageDraw.Draw(o); s = W / 800; x0, x1, y0 = int(W * .60), int(W * .95), H + int(58 * s); c = ramp(name); t = np.linspace(0, len(c) - 1.0001, x1 - x0); i = t.astype(int); f = (t - i)[:, None]; g = srgb((c[i] * (1 - f) + c[i + 1] * f)[None].repeat(int(16 * s), 0)); o.paste(Image.fromarray(g), (x0, y0))
    fm = lambda v: f"{v:.3g}"
    for q, a in ((0, "lm"), (.5, "mm"), (1, "rm")): d.text((x0 + q * (x1 - x0), y0 + int(31 * s)), fm(lo + q * (hi - lo)) + (" " + unit if q == 1 else ""), font=font(int(19 * s)), fill=(200, 198, 192), anchor=a)
    return o
def title(im, t, sub=""):
    W, H = im.size; h = int(W * .135); s = W / 800; o = Image.new("RGB", (W, H + h), (6, 6, 8)); o.paste(im, (0, 0)); d = ImageDraw.Draw(o); d.text((int(W * .04), H + int(16 * s)), t, font=font(int(30 * s)), fill=(238, 236, 230)); d.text((int(W * .04), H + int(58 * s)), sub, font=font(int(19 * s)), fill=(165, 163, 158)); return o
def element(d, n, e, lo=None, hi=None, relief=True, sub="share by mass"):
    a, _ = load(d, n); b = a[..., RELIEF] > 0; ppm = e in ("Th", "K", "U"); k = 1e6 if ppm else 100; w = np.maximum(a[..., :17].sum(2), 1e-9); x = a[..., EL.index(e)] / w * k
    if lo is None: lo, hi = np.percentile(x[b], [1, 99]); q = 10 ** np.floor(np.log10(max(hi - lo, 1e-3))) / 2; lo, hi = np.floor(lo / q) * q, np.ceil(hi / q) * q
    return bar(Image.fromarray(srgb(paint(x, b, lo, hi, SCALE[e], a[..., RELIEF] if relief else None))), lo, hi, SCALE[e], "ppm" if ppm else "%", NAME[e], sub)
# ---- instruments
def shares(d, n): a, _ = load(d, n); return a, a[..., RELIEF] > 0, a[..., :17] / np.maximum(a[..., :17].sum(2, keepdims=True), 1e-9)
def bands(d, n):
    a, j = load(d, n); return a, a[..., -1] > 0, j["um"]
def clementine(d, n):
    """Red 750/415, green 750/950, blue 415/750, each stretched between its 1st and 99th hundredth."""
    a, b, um = bands(d, n); v, r, i = a[..., 0], a[..., 1], a[..., 2]; o = [r / np.maximum(v, 1e-6), r / np.maximum(i, 1e-6), v / np.maximum(r, 1e-6)]; f = lambda x: np.clip((x - np.percentile(x[b], 1)) / np.ptp(np.percentile(x[b], [1, 99])), 0, 1); im = np.stack([f(x) for x in o], 2) ** 1.6 * 0.8 + 0.01; return Image.fromarray(srgb(np.where(b[..., None], im * np.clip(a[..., -1:], .5, 1.4), .0025)))
def lucey(v, r, i):
    """FeO and TiO2 in % from three bands, as Lucey et al. 2000 (constants PRIOR)."""
    fe = 17.427 * -np.arctan2(i / r - 1.19, r - 0.08) - 7.565; t = np.arctan2(v / r - 0.42, r); return fe, 3.708 * np.maximum(t, 0) ** 5.979
def lucey_map(d, n, which, lo, hi):
    a, b, _ = bands(d, n); fe, ti = lucey(a[..., 0], np.maximum(a[..., 1], 1e-6), a[..., 2]); x = fe * .7773 if which == "Fe" else ti * .5995
    return bar(Image.fromarray(srgb(paint(x, b, lo, hi, SCALE[which], a[..., -1]))), lo, hi, SCALE[which], "%", NAME[which] + " as Clementine would find it", "from light at 415, 750 and 950 nm")
def infrared(d, n):
    """Red: depth of the 1 um band; green: depth of the 2 um band; blue: 1.55 um brightness. Pyroxene yellow, olivine red, feldspar blue."""
    a, b, um = bands(d, n); R = {u: a[..., k] for k, u in enumerate(um[:-1])}; c1 = R[.75] + (R[1.55] - R[.75]) * (.95 - .75) / .8; c2 = R[1.55] * (R[1.55] / np.maximum(R[1.25], 1e-6)) ** 0.9; o = [1 - np.minimum(R[.95], R[1.05]) / np.maximum(c1, 1e-6), 1 - R[2.0] / np.maximum(c2, 1e-6), R[1.55]]; f = lambda x: np.clip((x - np.percentile(x[b], 1)) / np.ptp(np.percentile(x[b], [1, 99.7])), 0, 1); im = np.stack([f(x) for x in o], 2) ** 1.7 * .85 + .008
    return title(Image.fromarray(srgb(np.where(b[..., None], im * np.clip(a[..., -1:], .5, 1.4), .0025))), "Iron bands, near infrared", "red 1 µm depth, green 2 µm depth, blue 1.55 µm brightness")
def heat(d, n, lo=7.9, hi=8.5):
    a, b, _ = shares(d, n); return bar(Image.fromarray(srgb(paint(a[..., CF], b, lo, hi, "magnesium", a[..., RELIEF]))), lo, hi, "magnesium", "µm", "Silicate feature, thermal infrared", "wavelength of highest emission: short is feldspar")
# K-shell lines: energy keV, edge keV, absorption just above the edge cm2/g, light yield (PRIOR, rounded)
XL = dict(O=(.525, .543, 2.0e4, .008), Na=(1.041, 1.073, 7.0e3, .023), Mg=(1.254, 1.305, 5.3e3, .030), Al=(1.487, 1.560, 3.95e3, .040), Si=(1.740, 1.839, 3.19e3, .050), S=(2.307, 2.472, 2.07e3, .080), K=(3.313, 3.608, 1.24e3, .14), Ca=(3.691, 4.038, 1.02e3, .16), Ti=(4.510, 4.966, 6.9e2, .22), Fe=(6.403, 7.112, 4.08e2, .34))
def absorb(e, E): _, k, t, _y = XL[e]; return t * (k / E) ** 2.9 * (1.0 if E >= k else 0.11)
def xrays(f, mu0, mu, MK=15.0):
    """Line strengths of a flat soil under a flare of this temperature (thermal bremsstrahlung), primary fluorescence only."""
    kT = .08617 * MK; E = np.geomspace(.55, 14, 90); J = np.exp(-E / kT) / E; dE = np.gradient(E); M = sum(f[..., EL.index(e), None] * np.array([absorb(e, x) for x in E], np.float32) for e in XL); out = {}
    for e in ("Mg", "Al", "Si", "Ca", "Fe", "O"):
        L, k, _, y = XL[e]; m = sum(f[..., EL.index(q)] * absorb(q, L) for q in XL); up = np.array([absorb(e, x) if x >= k else 0 for x in E], np.float32); out[e] = f[..., EL.index(e)] * y * (J * dE * up / np.maximum(M / mu0[..., None] + (m / mu)[..., None], 1e-6)).sum(-1)
    return out
def xray(d, n, km_px=None, res=12.5, k=4):
    a, b, f = shares(d, n); s = slice(None, None, k); x = xrays(f[s, s], np.maximum(a[s, s, MU0], .02), np.maximum(a[s, s, MU], .05)); day = b[s, s] & (a[s, s, MU0] > .03); g = lambda q, lo, hi: np.clip((q - lo) / (hi - lo), 0, 1); r = {q: x[q] / np.maximum(x["Si"], 1e-9) for q in ("Mg", "Al", "Fe")}; ch = [g(r[q], *np.percentile(r[q][day], [2, 98])) for q in ("Fe", "Al", "Mg")]; shade = np.sqrt(np.clip(x["Si"] / np.percentile(x["Si"][day], 95), 0, 1.2)); im = (np.stack(ch, 2) * .85 + .05) * shade[..., None]
    H, W = b.shape; im = np.where(day[..., None], im, .0025); return title(Image.fromarray(srgb(im)).resize((W, H), Image.NEAREST), "X-ray glow under a flaring star", "red Fe/Si, green Al/Si, blue Mg/Si; dark side silent")
def radar(d, n):
    """70 cm echo with the sender behind the camera: iron and titanium soak it up; young blocky ground sends it back."""
    a, b, f = shares(d, n); C = (f[..., EL.index("Fe")] * 1.2865 + f[..., EL.index("Ti")] * 1.6683) * 100; loss = (.00053 + .00025 * C) * 1.8; mu = a[..., MU]; r = np.random.default_rng(3).gamma(12, 1 / 12, b.shape); x = (mu ** 1.4 * .0045 / loss * (.55 + 2.4 * np.minimum(a[..., FRESH], 1)) + .5 * np.exp(-((1 - mu) / .012))) * r; x = np.where(b, x, 0); return title(Image.fromarray(srgb(np.repeat((x / np.percentile(x[b], 97) * .7)[..., None], 3, 2))), "Radar echo at 70 cm", "dark: iron and titanium; bright: young blocks")
def gamma(d, n, e, lo, hi, km):
    a, _ = load(d, n); b = a[..., RELIEF] > 0; ppm = e in ("Th", "K", "U"); x = a[..., EL.index(e)] / np.maximum(a[..., :17].sum(2), 1e-9) * (1e6 if ppm else 100); return bar(Image.fromarray(srgb(paint(x, b, lo, hi, SCALE[e]))), lo, hi, SCALE[e], "ppm" if ppm else "%", NAME[e] + " from gamma rays", f"top half metre, blurred to {km} km")
def neutron(d, n, km, which="absorb"):
    a, _ = load(d, n); b = a[..., RELIEF] > 0; x = a[..., AGE] * 1e3 if which == "absorb" else a[..., CF]; lo, hi = np.percentile(x[b], [1, 99]); return bar(Image.fromarray(srgb(paint(x, b, lo, hi, "silicon"))), lo, hi, "silicon", "cm²/kg" if which == "absorb" else "", "Thermal neutrons soaked up" if which == "absorb" else "Neutrons just above thermal", f"{'iron, titanium, rare earths' if which == 'absorb' else 'dark where hydrogen brakes them'}; {km} km")
def grid(ims, w, gap=10, size=None):
    if size: ims = [i.resize((size, round(i.size[1] * size / i.size[0])), Image.LANCZOS) for i in ims]
    W, H = ims[0].size; h = -(-len(ims) // w); o = Image.new("RGB", (W * w + gap * (w - 1), H * h + gap * (h - 1)), (6, 6, 8))
    for i, m in enumerate(ims): o.paste(m, ((i % w) * (W + gap), (i // w) * (H + gap)))
    return o
if __name__ == "__main__":
    d, what = sys.argv[1], sys.argv[2]
    if what == "ways":      # one body through every instrument
        n, km = sys.argv[3], sys.argv[4]; ims = [title(Image.fromarray(true(d, n)), "As the eye would see it"), title(Image.fromarray(mineral(d, n, 8)), "Colour raised 8 times"), title(clementine(d, n + "-bands"), "Band ratios, as Clementine mapped", "red 750/415, green 750/950, blue 415/750 nm"), infrared(d, n + "-bands"), lucey_map(d, n + "-bands", "Fe", 0, 18), lucey_map(d, n + "-bands", "Ti", 0, 7), heat(d, n + "-map"), xray(d, n + "-map"), gamma(d, n + "-gamma", "Fe", 0, 18, km), gamma(d, n + "-gamma", "Th", 0, 5, km), neutron(d, n + "-gamma", km), radar(d, n + "-map")]
        grid(ims, 4, size=int(sys.argv[5]) if len(sys.argv) > 5 else None).save(f"{d}/{n}-ways.png")
    if what == "quick":
        ims = [Image.fromarray(true(d, n)) for n in sys.argv[4:]]; grid(ims, int(sys.argv[3])).save(f"{d}/_sheet.png")
    if what == "suite":     # body in true and raised colour, then elements
        n, power = sys.argv[3], float(sys.argv[4]); ims = [title(Image.fromarray(true(d, n)), "As the eye would see it"), title(Image.fromarray(mineral(d, n, power)), f"Colour raised {power:g} times")] + [element(d, n + "-map", e) for e in sys.argv[5].split(",")]
        grid(ims, int(sys.argv[6]) if len(sys.argv) > 6 else 4, size=int(sys.argv[7]) if len(sys.argv) > 7 else None).save(f"{d}/{n}-suite.png")
