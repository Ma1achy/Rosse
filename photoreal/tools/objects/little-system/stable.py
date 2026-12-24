"""stable.py: which set of orbits round the green giant holds together? Trials for the document; the chosen one is in record/worlds.ts and its own test."""
import subprocess, sys
def mu(g, R): return g * R * R
def moons(gG=7.85, kd=1.0, mult={}, J2=.02, phases=(0, 180, 0, 40, 200), mass={}, ecc={}):
    R = 6.24e7; k = 10.4
    L = [("bath", 7.85, 5.2e6, 27.184e6, 0, 0, 0, 0), ("slip", 2.31, 3.12e6, 43.152e6, 0, 0, 0, 0), ("ouch", 7.85, 6.24e6, 68.5e6, 0, .025, 0, 0), ("lump", .589, 6.76e5, 128.5e6, .235, 15, 10, 25), ("pip", .373, 4.576e5, 179.89e6, .171, 4.25, 2, 15)]
    s = f"{mu(gG, R)} {R} {J2}\n"
    for (n, g, r, a, e, i, O, w), M in zip(L, phases): s += f"{n} {mu(g, r) * mass.get(n, 1)} {a * k * kd * mult.get(n, 1)} {ecc.get(n, e)} {i} {O} {w} {M}\n"
    return s
def trial(runs, years=3000, per=24):
    todo = list(runs.items())
    while todo:
        now, todo = todo[:4], todo[4:]; ps = []
        for k, t in now: p = subprocess.Popen(['target/nbody', str(years), str(per)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); p.stdin.write(t); p.stdin.close(); ps.append((k, p))
        for k, p in ps: print('==', k); print(p.stdout.read())
if __name__ == '__main__':
    b = (0, 0, 180, 40, 200)
    trial({'as published': moons(), 'as published, other phases': moons(phases=b), 'giant 15 m/s2': moons(gG=15), 'giant 25 m/s2': moons(gG=25), 'giant 25, other phases': moons(gG=25, phases=b), 'giant 25, third': moons(gG=25, phases=(0, 90, 135, 40, 200)), 'giant 15, other': moons(gG=15, phases=b), 'giant 12': moons(gG=12)}, 1000)
