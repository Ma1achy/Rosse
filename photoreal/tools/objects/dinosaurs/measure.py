"""measure.py: the grown bodies against published numbers. Lengths along the bones as grown, m; mass from the volume of the skin times the share of air in the coat record, kg.
S: a source in docs/objects/dinosaurs-sources.md gave the number; P: from memory, to be checked."""
import re, subprocess, sys
B = '../body/target/release/body'
T = {
 'tyrannosaurus': (('femur.l', 1.321, 'S1'), ('tibia.l', 1.14 + .04, 'S1 with ankle'), ('head', 1.394, 'S2'), ('humerus.l', .385, 'P'), ('mtars.l', .67, 'P'), ('long', 12.29, 'S1'), ('mass', (6000, 9500), 'S1')),
 'brachiosaurus': (('humerus.l', 2.04, 'P'), ('femur.l', 2.03, 'P'), ('radius.l', 1.27, 'P Giraffatitan'), ('tibia.l', 1.12 + .04, 'P Giraffatitan'), ('mcarp.l', .63, 'P Giraffatitan'), ('neck', 8.5, 'P Giraffatitan'), ('long', (18, 22), 'S7'), ('mass', (28300, 46900), 'S7')),
 'microraptor': (('femur.l', .086, 'S16'), ('humerus.l', .073, 'P'), ('tibia.l', .112, 'P'), ('mtars.l', .057, 'P'), ('long', (.7, .83), 'P'), ('mass', (.5, 1.4), 'P')),
 'triceratops': (('leg', 1.81, 'S10 femur+tibia'), ('femur.l', 1.10, 'P'), ('humerus.l', .74, 'P'), ('long', (7.9, 9.0), 'S9'), ('mass', (6100, 12000), 'S9')),
 'edmontosaurus': (('femur.l', 1.152, 'S13'), ('tibia.l', 1.02 + .04, 'P'), ('humerus.l', .60, 'P'), ('long', (9, 12), 'S13'), ('mass', (4000, 7960), 'S13')),
 'stegosaurus': (('femur.l', .87, 'P'), ('humerus.l', .46, 'P'), ('tibia.l', .51 + .03, 'P'), ('long', 5.6, 'P'), ('mass', 1600, 'S14')),
 'borealopelta': (('long', 5.5, 'P'), ('mass', 1300, 'S15')),
 'quetzalcoatlus': (('span', (10, 11), 'S26'), ('mass', (200, 250), 'S26')),
 'elasmosaurus': (('long', 10.3, 'S27'), ('neck', 7.1, 'S27')),
}
print('| Animal | What | Published | Ours | Off | Source |\n|---|---|---|---|---|---|')
for n, rows in T.items():
    t = subprocess.run([B, f'records/{n}.body', 'fine=2.2', 'list=1'], capture_output=True, text=True).stdout
    b = {m[0]: [float(x) for x in m[1:]] for m in re.findall(r'bone (\S+)\s+at (\S+) (\S+) (\S+) to (\S+) (\S+) (\S+)', t)}
    ln = {k: ((v[3] - v[0])**2 + (v[4] - v[1])**2 + (v[5] - v[2])**2)**.5 for k, v in b.items()}
    s = open(f'records/{n}.coat').read(); air = float(re.search(r'^air (\S+)', s, re.M)[1]); got = dict(ln); chain = lambda p: sum(v for k, v in ln.items() if re.fullmatch(p + r'\d+', k))
    got['neck'] = chain('neck'); got['long'] = ln['head'] + chain('neck') + chain('trunk') + chain('loin') + chain('tail'); got['leg'] = ln.get('femur.l', 0) + ln.get('tibia.l', 0); got['mass'] = float(re.search(r'whole\s+(\S+) kg', t)[1]) * air
    if 'wing5.l' in b: got['span'] = 2 * b['wing5.l'][4]
    for k, p, src in rows:
        v = got[k]; lo, hi = p if isinstance(p, tuple) else (p, p); off = 0 if lo <= v <= hi else (v / lo - 1 if v < lo else v / hi - 1)
        name = {'long': 'whole length', 'mass': 'mass, kg', 'leg': 'thigh and shank'}.get(k, k.replace('.l', '')); g = lambda x: f'{x:.0f}' if x > 99 else f'{x:.3g}'
        print(f'| {n} | {name} | {g(lo) if lo == hi else g(lo) + " to " + g(hi)} | {g(v)} | {"inside" if lo != hi and off == 0 else f"{off*100:+.0f} %"} | {src} |')
