"""scutes.py RECORD: sets rows of ridged scutes over the back of an armoured body, on the surface its own `bulk` and `neckflesh` lofts give, and writes them into the record between `# scutes` and `# end of scutes`."""
import math, re, sys
p = f'records/{sys.argv[1]}.body'; s = open(p).read(); S = {}
for m in re.finditer(r'^loft (bulk|neckflesh).*\n((?:  .*\n)+)', s, re.M):
    for l in m[2].splitlines(): w = l.split(); S.setdefault(re.sub(r'\d', '', w[0]), []).append((int(re.sub(r'\D', '', w[0])) + float(w[1]), float(w[2]), float(w[4]), float(w[5]) if len(w) > 5 and '=' not in w[5] else 2.))
def at(b, t):
    q = sorted(S[re.sub(r'\d', '', b)]); x = int(re.sub(r'\D', '', b)) + t
    if x <= q[0][0]: return q[0][1:]
    for a, c in zip(q, q[1:]):
        if x <= c[0]: k = (x - a[0]) / (c[0] - a[0]); return tuple(u + (v - u) * k for u, v in zip(a[1:], c[1:]))
    return q[-1][1:]
rows = [('neck4',.5),('neck2',.6),('trunk6',.85),('trunk6',.1),('trunk5',.25),('trunk4',.7),('trunk4',.1),('trunk3',.45),('trunk2',.8),('trunk2',.1),('trunk1',.5),('loin1',.1),('loin1',.9),('loin2',.7),('tail1',.8),('tail2',.8),('tail3',.8),('tail4',.8),('tail6',0),('tail7',0),('tail8',0),('tail9',0),('tail10',0),('tail11',0),('tail12',0)]
o, k = '# scutes\n', 0
for r, (b, t) in enumerate(rows):
    u, w, e = at(b, t); band = r < 4; n = 3 if band else 6 if w > .46 else 5 if w > .34 else 3 if w > .10 else 2
    for j in range(n):
        off = .5 if band else .5 + .0 * r; a = math.radians(90 - (j + off) * (92 if n > 2 else 78) / n); c, q = math.cos(a), math.sin(a); rr = (abs(c)**e + abs(q)**e)**(-1 / e); y, z = w * c * rr, u * q * rr; sp = math.degrees(math.atan2(abs(c)**(e - 1) / w, max(q, 0)**(e - 1) / u)); side = j == n - 1
        size = (.100 if band else .060 + .052 * w) * (1.2 if side else 1) * (.86 + .28 * ((r * 7 + j * 5) % 11) / 10); h = size * (.40 if not side else .95)
        if w < .09: size, h = .045, .030 if not side else .055
        if r == 3 and side: o += f'horn spine~ {b} {t} {z-.05:.3f} {y-.05:.3f} len=.56 r=.075 dir=118,72 curve=22 flat=.62\n'; continue
        k += 1; o += f'plate s{k}~ {b} {t + (.22 if j % 2 and not band else 0):.2f} {z-.006-.016*size/.1:.3f} {y-.008*c:.3f} len={h+.016:.3f} wide={size:.3f} t={size*.74:.3f} foot=.97 at=.03 sweep=.75 sharp=1.25 wave=.07 rings=4 dir=90,{sp:.0f}\n'
o += '# end of scutes\n'
s = re.sub(r'# scutes\n.*?# end of scutes\n', '', s, flags=re.S); s = re.sub(r'^(plate s\d+|horn spine)~.*\n', '', s, flags=re.M); s = s.replace('fine face~', o + 'fine face~', 1); open(p, 'w').write(s); print(k, 'scutes on each side')
