"""sounds.py [test]: voices as records, never as made sound. Prints sounds.json. Everything here is LIKELY at best: no voice box of a large dinosaur is known (S37).
Tone of a throat closed at the mouth: quarter wave of its length, c/4L. Tone of a crest pipe open at both ends: c/2L. Air takes away more the higher the tone: 0.1 dB/km at 30 Hz, 1 dB/km at 250 Hz (PRIOR), so low calls go far."""
import json, math, re, subprocess, sys
from pathlib import Path
H = Path(__file__).parent; B = H / '../body/target/release/body'
W = {'earth': (343, 'now'), 'w34': (342, 'as ours'), 'w30': (352, 'thick and hot')}
WHO = {'tyrannosaurus': ('closed-mouth boom, felt as much as heard; hiss', 'likely'), 'brachiosaurus': ('hum below hearing; tail and foot thuds', 'guess'), 'triceratops': ('grunts and a low boom, frill flushed', 'guess'), 'edmontosaurus': ('honk and boom; young squeak like chicks', 'likely'), 'stegosaurus': ('hiss, plates rattle little', 'guess'), 'borealopelta': ('low grunt', 'guess'), 'microraptor': ('no song: the voice organ of birds is known only from 66 to 68 million years ago; hiss, chirr, clap', 'likely'), 'quetzalcoatlus': ('beak clatter, wing beats', 'guess'), 'elasmosaurus': ('nothing known; none given', 'unknown'),
 'reedhorn': ('chord of crest pipes', 'invented'), 'ossar': ('speech: two tones at once, throat and nose', 'invented'), 'spanneck': ('hum through the ground by the pier legs', 'invented'), 'tallwalker': ('one very low note at dusk', 'invented'), 'kilnback': ('fins click as they cool', 'invented'), 'twintail': ('tail tips crack', 'invented')}
def throat(n):
    p = H / f'records/{n}.body'; p = p if p.exists() else H / f'elsewhere/{n}.body'; t = subprocess.run([B, p, 'fine=9', 'list=1'], capture_output=True, text=True).stdout
    return sum(math.dist([float(x) for x in m[1:4]], [float(x) for x in m[4:7]]) for m in re.findall(r'bone (neck\d+|head)\s+at (\S+) (\S+) (\S+) to (\S+) (\S+) (\S+)', t))
def far(f, dB=110, quiet=35):  # km at which a call of dB at 1 m sinks into the quiet of a wood
    a = .1 * (f / 30)**1.09; lo, hi = .001, 300.
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if dB - 20 * math.log10(m * 1000) - a * m > quiet else (lo, m)
    return lo
def records():
    o = []
    for n, (what, how) in WHO.items():
        w = 'w30' if n == 'kilnback' else 'w34' if how == 'invented' else 'earth'; c = W[w][0]; L = throat(n); r = dict(who=n, world=w, voice=what, how_sure=how, throat_m=round(L, 2), tone_hz=round(c / 4 / L, 1))
        if n == 'reedhorn': r['pipes_hz'] = [round(c / 2 / x) for x in (1.62 + .5, 1.18 + .5, 1.02 + .5, .60 + .5)]
        if n not in ('elasmosaurus', 'kilnback', 'twintail'): r['heard_km'] = round(far(r['tone_hz'], 118 if L > 2 else 95), 1)
        r['heard_by_people'] = 'no, felt' if r['tone_hz'] < 20 else 'yes'; o.append(r)
    return o
if __name__ == '__main__':
    if sys.argv[1:] == ['test']:
        assert abs(343 / 2 / 3.5 - 49) < 1  # a crest pipe of 3.5 m gives the 48 Hz printed for Parasaurolophus (S36)
        assert far(30) > 2 * far(1000, 110) and records()[0]['tone_hz'] < 60; print('ok')
    else: (H / 'sounds.json').write_text(json.dumps(records(), indent=1)); print((H / 'sounds.json').read_text()[:1500])
