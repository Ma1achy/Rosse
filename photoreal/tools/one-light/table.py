"""Scores as a table: table.py [row=all] [cols...] < out/score.tsv ; the last line for a scene, rival and row wins."""
import sys
NAMES = "share bias mid worst noise detail leak MB Mreads Msums Mrays rd/px sum/px ray/px".split()
row = next((a[4:] for a in sys.argv[1:] if a.startswith("row=")), "all")
cols = [a for a in sys.argv[1:] if "=" not in a] or ["bias", "mid", "worst", "detail", "leak"]
d = {}
for l in sys.stdin:
    p = l.rstrip("\n").split("\t")
    if len(p) == 17 and p[2] == row:
        d[(p[0], p[1])] = dict(zip(NAMES, p[3:]))
print("scene".ljust(10), "how".ljust(22), *[c.rjust(8) for c in cols], "   noise")
if "grid" in sys.argv:
    c = next(c for c in cols if c != "grid")
    hs = list(dict.fromkeys(h for _, h in d))
    ss = list(dict.fromkeys(s for s, _ in d))
    print("scene".ljust(10), *[h[-9:].rjust(9) for h in hs], "    noise")
    for s in ss:
        print(s.ljust(10), *[d.get((s, h), {}).get(c, "-").rjust(9) for h in hs], next(d[(s, h)]["noise"] for h in hs if (s, h) in d).rjust(9))
    sys.exit()
last = None
for (s, h), v in sorted(d.items(), key=lambda e: e[0][0]):
    if last and last != s:
        print()
    last = s
    print(s.ljust(10), h.ljust(22), *[v[c].rjust(8) for c in cols], v["noise"].rjust(8))
