"""Tables of docs/one-light.md from the score files: filldoc.py rivals.tsv choice.tsv cheap.tsv doc.md"""
import sys
NAMES = "share bias mid worst noise detail leak MB Mreads Msums Mrays rd/px sum/px ray/px".split()

d = {}
for i, f in enumerate(sys.argv[1:4]):
    for l in open(f):
        p = l.rstrip("\n").split("\t")
        if len(p) == 17 and not (i == 0 and p[1] in ("lean", "choice")):
            d[(p[0], "cheap" if i == 2 else p[1], p[2])] = dict(zip(NAMES, map(float, p[3:])))
SC = dict(galaxy="Galaxy", three="Three galaxies", nebula="Star in its nebula", echo="Flash and echo", lightning="Lightning in cloud", dusk="Storm at dusk", wood="Wood, sun, lantern",
          cave="Cave with lava", town="Town, 5,000 lamps", harbour="Harbour and ship", rings="Ringed planet, moon", deep="Deep water")
f3 = lambda x: f"{x:.3f}".lstrip("0")


def rows(hs, row, scenes, noise=True, bold=True):
    out = []
    for s in scenes:
        v = [d[(s, h, row)]["mid"] for h in hs]
        m = min(v)
        out.append("| " + " | ".join([SC[s]] + [("**" + f3(x) + "**") if bold and x <= 1.1 * m else f3(x) for x in v] + ([f3(d[(s, hs[0], row)]["noise"])] if noise else [])) + " |")
    return out


hs = ["plan", "plan9", "cache", "cascade", "probes", "sampler", "lean", "choice"]
al = rows(hs, "all", SC)
best = [s for s in SC if d[(s, "choice", "all")]["mid"] <= 1.1 * min(d[(s, h, "all")]["mid"] for h in hs)]
print(len(best), "best or level:", best)
wk = []
for s in SC:
    g = lambda h, c: d[(s, h, "all")][c]
    wk.append("| " + " | ".join([SC[s]] + [f"{g(h, 'Mreads'):,.0f}" for h in ["plan", "cache", "cascade", "probes", "lean", "choice"]] + [f"{g('plan', 'rd/px'):,.0f}", f"{g('choice', 'rd/px'):,.0f}"]) + " |")
pt = []
hp = ["plan", "cache", "cascade", "probes", "sampler", "choice"]
for row, name in [("strong", "Strong"), ("weak", "Weak"), ("rest", "Soft")]:
    pt.append(f"| **{name}** | " + " | ".join([" "] * 7) + " |")
    pt += rows(hp, row, [s for s in SC if (s, "choice", row) in d])
ch = [s for s in SC if (s, "cheap", "all") in d]
eq = "**The choice with the plan's own work** (8 rays, 2 rounds, 24 for the sky; reads in millions, then error, against the plan's): " + "; ".join(
    f"{SC[s].lower()} {d[(s, 'cheap', 'all')]['Mreads']:.0f}, {f3(d[(s, 'cheap', 'all')]['mid'])} against {d[(s, 'plan', 'all')]['Mreads']:.0f}, {f3(d[(s, 'plan', 'all')]['mid'])}" for s in ch) + "."
t = open(sys.argv[4]).read()
for k, v in [("@@ALL@@", al), ("@@WORK@@", wk), ("@@PARTS@@", pt), ("@@EQUAL@@", [eq])]:
    t = t.replace(k, "\n".join(v))
open(sys.argv[4], "w").write(t)
