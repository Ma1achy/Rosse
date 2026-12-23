"""clip.py <capture> <n> <x,y,w,h>: consecutive frames. Flicker = RMS change of the error from one frame to the next, in display levels."""
import sys, json, numpy as np, study as S
v, n = sys.argv[1], int(sys.argv[2]); S.CROP = [int(a) for a in sys.argv[3].split(',')]; m = S.meta(v); R = m['radii']; at = S.CROP[:2]
kext = np.array(m['camera'][0]['kext'][:3], 'f4'); disp = None; last = {}; tot = {}
ARMS = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {'1:2': [(1, 2)], '1:2 4.8:4': [(1, 2), (4.8, 4)], '2.9:2': [(2.9, 2)], '2.9:2 10.5:4': [(2.9, 2), (10.5, 4)]}
for k in range(n):
    sc = S.scale(m, k); ref, one, s4 = (S.load(v, k, x) for x in ('exact', 'seg1', 'step4')); now = S.compose(one, kext)[0]
    if disp is None: disp = S.Display(S.upsample(S.tent(now * sc)), S.rgba(v, k))
    D = lambda E, t=False: disp(S.upsample(S.tent(E * sc) if t else E * sc)); X = D(S.compose(ref, kext)[0]); a = {'today': D(now, True), 'today, no tent': D(now)}
    for q, c in ARMS.items():
        a[q + ' shape'] = D(S.graded(ref, kext, R, c, at, order=3)[0]); a[q + ' frame'] = D(S.graded(one, kext, R, c, at, order=3)[0], True)
        a[q + ' frame, steps/4'] = D(S.graded(s4, kext, R, c, at, order=3)[0], True)
    for q, x in a.items():
        e = (x - X).astype('f4'); t = tot.setdefault(q, dict(flicker=[], p99=[], over2=[], rms=[])); s = S.score(x, X); t['p99'].append(s['p99']); t['over2'].append(s['over2']); t['rms'].append(float(np.sqrt((e ** 2).mean())))
        if q in last: t['flicker'].append(float(np.sqrt(((e - last[q]) ** 2).mean())))
        last[q] = e
for q, t in tot.items(): print(f"{q:32s} flicker {np.mean(t['flicker']):.2f} rms {np.mean(t['rms']):.2f} p99 {np.mean(t['p99']):.1f} over2 {100*np.mean(t['over2']):.1f}%")
json.dump(tot, open(f'{S.ROOT}raw/clip-{v}.json', 'w'))
