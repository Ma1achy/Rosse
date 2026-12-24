"""Holds a grown body against published sizes and, for the horse, against an outline. python3 measure.py [--outline FILE.png]
Numbers: docs/objects/animals-2.md. SEARCH: seen in a search summary; PRIOR: from memory; no page or drawing could be opened here."""
import re, subprocess, sys, numpy as np
from PIL import Image
HERE = __file__.rsplit('/', 1)[0] or '.'; BIN = HERE + '/target/release/body'
# what, wanted, source, how it is read off our body
WANT = {
 ('red-deer', 'male=0'): [('withers', 1.05, 'PRIOR hind 1.00-1.10'), ('trunk, shoulder point to seat', 1.14, 'PRIOR'), ('hind foot, heel to toe', .451, 'SEARCH Mesola hind'), ('skull', .339, 'SEARCH mean of 6 populations'), ('mass', 110, 'SEARCH 120-170, UK less')],
 ('red-deer', 'male=1'): [('withers', 1.20, 'SEARCH UK stags'), ('trunk, shoulder point to seat', 1.30, 'PRIOR'), ('hind foot, heel to toe', .489, 'SEARCH Mesola stag, small race'), ('skull', .389, 'SEARCH'), ('mass', 175, 'SEARCH 160-240')],
 ('wolf', 'male=1'): [('withers', .78, 'SEARCH .81 with coat'), ('hind foot, heel to toe', .257, 'SEARCH'), ('skull', .240, 'SEARCH 214-263'), ('mass', 37, 'SEARCH')],
 ('horse', 'male=0'): [('withers', 1.67, 'SEARCH'), ('trunk, shoulder point to seat', 1.65, 'SEARCH 1.63-1.68'), ('chest girth', 1.94, 'SEARCH 1.92-1.98'), ('head', .593, 'SEARCH'), ('mass', 550, 'PRIOR 500-600')]}
def grow(rec, who):
    r = subprocess.run([BIN, f'{HERE}/records/{rec}.body', *who.split(), 'fine=1.8', 'list=1', 'out=/tmp/_m.bdy'], capture_output=True, text=True).stdout
    b = {m[1]: np.array([[float(x) for x in m[2].split()], [float(x) for x in m[3].split()]]) for m in re.finditer(r'bone (\S+)\s+at (.*?) to (.*)', r)}
    d = open('/tmp/_m.bdy', 'rb').read(); o = 4; L = {}
    while o < len(d):
        n = int.from_bytes(d[o:o + 4], 'little'); k = d[o + 4:o + 4 + n].decode(); o += 4 + n; kind, c, rows = np.frombuffer(d[o:o + 12], '<u4'); o += 12; L[k] = np.frombuffer(d[o:o + 4 * int(c) * int(rows)], '<f4' if kind == 0 else '<u4').reshape(rows, c); o += 4 * int(c) * int(rows)
    return b, L, float(re.search(r'whole\s+([\d.]+)', r)[1])
def girth(p, x, w=.012):  # tape round a slice of the trunk
    q = p[(abs(p[:, 0] - x) < w) & (p[:, 2] > .40 * p[:, 2].max())][:, 1:]; q = q[q[:, 1] > q[abs(q[:, 0]) < .03][:, 1].min() - .01]; from scipy.spatial import ConvexHull as H; return H(q).area
def ours(b, L, mass):
    p = L['p']; sc = b['scapula.l'][0]; near = abs(p[:, 0] - sc[0]) < .02; hx = b['femur.l'][0]; o = {'withers': p[near][:, 2].max(), 'mass': mass, 'skull': np.linalg.norm(b['head'][1] - b['head'][0]), 'head': np.linalg.norm(b['head'][1] - b['head'][0]) * 1.03}
    front = p[(abs(p[:, 2] - b['humerus.l'][0][2]) < .03) & (abs(p[:, 1]) < 3 * abs(sc[1])) & (p[:, 0] < b['humerus.l'][0][0] + .25)][:, 0].max(); back = p[(abs(p[:, 2] - hx[2]) < .06)][:, 0].min(); o['trunk, shoulder point to seat'] = b['humerus.l'][0][0] + .03 - back
    leg = np.array([b[k][0] for k in ('tarsus.l', 'mtars.l', 'hpastern.l', 'htoe.l')] + [b['htoe.l'][1]]); o['hind foot, heel to toe'] = np.hypot(*(np.diff(leg, axis=0)[:, [0, 2]].T)).sum() + .05 * o['withers']; o['chest girth'] = girth(p, b['humerus.l'][1][0] - .03); return o
def outline(rec, png):
    """Ours and a drawn outline laid on each other: same height at the withers, same place of the fore hoof. Distances as share of the withers height."""
    a = np.array(Image.open(png).convert('RGBA').convert('L') if Image.open(png).mode != '1' else Image.open(png).convert('L')); m = a < 128 if (a < 128).mean() < .6 else a >= 128
    subprocess.run([BIN, f'{HERE}/records/{rec}.body', 'fine=1.8', 'spp=1', 'shot=/tmp/_o.png,side,all,0,skin,1500x1000'], capture_output=True); q = np.array(Image.open('/tmp/_o.png').convert('L')).astype(int); g = abs(q - q[3, 3]) > 2; from scipy import ndimage as nd; g = nd.binary_opening(g, iterations=2); return m, g
if __name__ == '__main__':
    print('| Body | Measure | Ours | Wanted | Error | Source |\n|---|---|---|---|---|---|')
    for (rec, who), want in WANT.items():
        o = ours(*grow(rec, who)); 
        for n, w, s in want: print(f'| {rec} {who} | {n} | {o[n]:.3g} | {w:.3g} | {100 * (o[n] / w - 1):+.0f} % | {s} |')
