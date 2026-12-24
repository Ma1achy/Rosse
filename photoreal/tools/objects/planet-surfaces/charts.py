"""Charts of the generated bodies beside measurements: python3 charts.py data.json out.png"""
import json, sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = json.load(open(sys.argv[1]))
INK, MUTE, GRID, BG, A, B = "#191919", "#666666", "#e6e6e6", "#ffffff", "#257de0", "#f47230"
plt.rcParams.update({"font.family": "Inter, DejaVu Sans".split(", "), "font.size": 11, "text.color": INK, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE, "axes.edgecolor": GRID, "figure.facecolor": BG, "axes.facecolor": BG})
f, ax = plt.subplots(2, 3, figsize=(17, 9.6), dpi=110); ax = ax.ravel()
for a in ax:
    a.grid(color=GRID, lw=.8); a.set_axisbelow(True); [a.spines[s].set_visible(False) for s in ("top", "right")]
def title(a, t): a.set_title(t, loc="left", fontsize=12.5, color=INK, pad=10)
def pts(a, x, y, c, l): a.plot(x, y, "o", ms=9, mfc=c, mec=BG, mew=2, label=l, zorder=5)
a = ax[0]; km = [x / 1000 for x in d["sizes"]]
a.loglog(km, d["moon"], color=A, lw=2, label="Moon-like, generated"); a.loglog(km, d["mars"], color=B, lw=2, label="Mars-like, generated")
pts(a, [1, 5, 20], [1296879, 83000, 6972], A, "Moon, mapped (Robbins 2019)"); pts(a, [1], [384343], B, "Mars, mapped (Robbins and Hynek 2012)")
a.set_xlabel("diameter, km"); a.set_ylabel("craters wider than this, whole body"); title(a, "Crater counts"); a.legend(frameon=False, fontsize=9.5)
a = ax[1]; a.semilogx(d["bases"], d["highland"], color=A, lw=2, label="highland, generated"); a.semilogx(d["bases"], d["mare"], color=B, lw=2, label="mare, generated")
pts(a, [17], [7.5], A, "highland, laser altimeter (Rosenburg 2011)"); pts(a, [17], [2.0], B, "mare, laser altimeter"); a.set_ylim(0, 13); a.set_xlabel("baseline, m"); a.set_ylabel("median slope, degrees"); title(a, "Slopes of the Moon-like body"); a.legend(frameon=False, fontsize=9.5)
a = ax[2]; h = [i / 200 * 24 for i in range(200)]; a.plot([(x + 12) % 24 for x in h[100:] + h[:100]], d["day"][100:] + d["day"][:100], color=A, lw=2)
a.set_xlim(0, 24); a.set_ylim(70, 430); a.set_xticks([0, 6, 12, 18, 24]); a.axhline(400, color=MUTE, lw=1, ls=(0, (4, 3))); a.axhline(100, color=MUTE, lw=1, ls=(0, (4, 3))); a.text(.4, 404, "measured noon, about 400 K", color=MUTE, fontsize=9.5); a.text(8.2, 104, "measured night, under 100 K", color=MUTE, fontsize=9.5)
a.set_xlabel("local time, 24ths of a lunar day"); a.set_ylabel("surface temperature, K"); title(a, "Lunar equator through a day")
rows = [("Moon", .155, .12, .092, .11), ("Mars", .161, .17, .20, .25), ("Europa-like", .565, .67, .60, .68), ("Earth", .184, .434, .28, .306)]
for a, i, t in ((ax[3], 1, "Geometric albedo, 0.55 micron"), (ax[4], 3, "Bond albedo")):
    for k, r in enumerate(rows): a.plot([r[i], r[i + 1]], [-k, -k], color=GRID, lw=3, zorder=2)
    pts(a, [r[i] for r in rows], [-k for k in range(4)], A, "generated"); pts(a, [r[i + 1] for r in rows], [-k for k in range(4)], B, "measured")
    a.set_yticks([-k for k in range(4)], [r[0] for r in rows]); a.set_xlim(0, .8); a.set_ylim(-3.6, .6); a.set_xlabel("albedo"); a.grid(axis="y", visible=False); title(a, t); a.legend(frameon=False, fontsize=9.5, loc="upper right")
a = ax[5]; n = len(d["earthT"]); x = [math.degrees(math.asin(-1 + (i + .5) * 2 / n)) for i in range(n)]
a.plot(x, d["earthT"], color=A, lw=2, label="Earth-like"); a.plot(x, d["oceanT"], color=B, lw=2, label="Ocean world"); a.axhline(0, color=MUTE, lw=1); a.set_xticks([-90, -60, -30, 0, 30, 60, 90]); a.set_xlabel("latitude, degrees"); a.set_ylabel("sea-level temperature, C"); title(a, "Zonal temperature from the energy balance"); a.legend(frameon=False, fontsize=9.5)
f.tight_layout(pad=2); f.savefig(sys.argv[2])
