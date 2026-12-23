"""Finished pictures from the linear floats: python3 sheets.py <floats dir> <out dir> [name ...]. Skips what is not drawn yet."""
import sys, os
from develop import *
D, O = sys.argv[1], sys.argv[2]; only = sys.argv[3:]
P = Image.fromarray; big = lambda im, s=1600: im.resize((s, round(im.size[1] * s / im.size[0])), Image.LANCZOS)
have = lambda *n: all(os.path.exists(f"{D}/{x}.json") for x in n)
# world: elements (with fixed scales where a published map has one), power of the raised colour, exposure target, columns
W = {"moon": ("Fe:0:17 Ti:0:6 O:40:47 Al:2:18 Th:0:6 Mg:0:10", 7, .5, 4), "mercury": ("Mg:7:17 Al:4:9 S:1:4 C:0:2", 9, .45, 3), "mars": ("Fe:11:19 Si:17:24 S:0:3 K:1000:5000", 3, .34, 3),
     "ice": ("H:6:11.2 S:0:12 Na:0:18 Mg:0:5", 3, .5, 3), "sulphur": ("S:0:100 O:0:50 Si:0:22 Fe:0:18", 1.5, .45, 3), "carbon": ("C:0:95 Si:0:32 O:0:40 Fe:0:6", 1.5, .42, 3), "metal": ("Fe:20:95 S:0:26 O:0:40 Mg:0:18", 6, .45, 3)}
def save(im, n): im.save(f"{O}/{n}.png", optimize=True); print(n, im.size, flush=True)
def world(n):
    els, pw, to, col = W[n]; t = P(true(D, n, to)); m = P(mineral(D, n, pw, to)); save(t, n); save(m, n + "-raised")
    ims = [title(t, "As the eye would see it"), title(m, f"Colour raised {pw:g} times", "brightness untouched")] + [big(element(D, n + "-map", e.split(":")[0], *map(float, e.split(":")[1:]))) for e in els.split()]; save(grid(ims, col, size=800), n + "-elements")
for n in W:
    if (not only or n in only) and have(n, n + "-map"): world(n)
if (not only or "crater" in only) and have("crater", "crater-map"):
    t = P(true(D, "crater", .5)); m = P(mineral(D, "crater", 7, .5)); save(t, "crater"); save(grid([title(t, "As the eye would see it"), title(m, "Colour raised 7 times", "brightness untouched"), big(element(D, "crater-map", "Fe", 0, 17)), big(element(D, "crater-map", "Al", 2, 17))], 2, size=1400), "crater-elements")
if (not only or "ways" in only) and have("moon", "moon-map", "moon-bands", "moon-gamma"):
    n, km = "moon", 150; ims = [title(P(true(D, n)), "As the eye would see it"), title(P(mineral(D, n, 7)), "Colour raised 7 times", "brightness untouched"), title(clementine(D, n + "-bands"), "Band ratios, as Clementine mapped", "red 750/415, green 750/950, blue 415/750 nm"), infrared(D, n + "-bands"), lucey_map(D, n + "-bands", "Fe", 0, 17), lucey_map(D, n + "-bands", "Ti", 0, 6), heat(D, n + "-map"), xray(D, n + "-map"), gamma(D, n + "-gamma", "Fe", 0, 17, km), gamma(D, n + "-gamma", "Th", 0, 6, km), neutron(D, n + "-gamma", km), radar(D, n + "-map")]
    save(grid(ims, 4, size=800), "moon-instruments")
if (not only or "mars-gamma" in only) and have("mars-gamma"): save(grid([gamma(D, "mars-gamma", "Fe", 13, 17, 540), gamma(D, "mars-gamma", "H", 0, 6, 540), neutron(D, "mars-gamma", 540, "epi")], 3, size=800), "mars-gamma")
A = [("S", "stony: chondrite with metal"), ("C", "dark: wet clays, tar"), ("X", "metal and enstatite"), ("V", "basalt crust, like Vesta"), ("E", "nearly pure enstatite"), ("D", "red organics"), ("A", "mantle olivine")]
if (not only or "asteroids" in only) and have(*["asteroid-" + a for a, _ in A]):
    pc = lambda n: (lambda r, b: float(np.percentile((r @ Y)[b], 50)))(*light(D, n)); row = [title(P(true(D, "asteroid-" + a, e=2.4)), f"Class {a}", s) for a, s in A]; save(grid(row, 4, size=800), "asteroids"); save(grid([title(P(true(D, "asteroid-" + a, to=.45)), f"Class {a}", s + "; own exposure") for a, s in A], 4, size=800), "asteroids-own-exposure")
