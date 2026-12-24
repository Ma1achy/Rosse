"""Sound for a clip, made from nothing but numbers. python3 ears.py IN.ear OUT.wav KIND seconds=11 [slow=1] [from=0]
Each source is struck as its body would ring: a push whose length follows from two stones meeting, then the body's own tones, damped by the silicone in its joints.
That dry sound is then sent along every way the tracer found from the source to the listener, in three bands of pitch, so echoes in the ear and in the picture are the same echoes.
kinds: step (footfalls and a last chord), knock (a hollow stone struck, answered from far)."""
import sys, wave, numpy as np
FS = 48000
def read(p):
    out = []
    for l in open(p):
        v = l.split()
        if l[0] == '#': continue
        if v[0] == 'source': out.append((float(v[1]), []))
        else: out[-1][1].append([float(x) for x in v])
    return [(t, np.array(r).reshape(-1, 7)) for t, r in out]
def bands(x):
    """Splits at 1.1 and 7.7 kHz, halfway between the three pitches by ratio; the parts add up to the whole."""
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / FS); lo = 1 / (1 + (q / 1100) ** 4); hi = 1 - 1 / (1 + (q / 7700) ** 4); return [np.fft.irfft(f * w, len(x)) for w in (lo, np.maximum(0, 1 - lo - hi), hi)]
def way(rows, band, ear, rng, dt=.002):
    """Echo strength by moment, as pressure: the root of the energy in each 2 ms, spread over random grains; the first arrival is a single push."""
    n = int(dt * FS); h = np.zeros(900 * n + n)
    if not len(rows): return h
    e = rows[:, 1 + 3 * ear + band]; k0 = int(np.argmax(e > 0))
    for i, x in zip(rows[:, 0].astype(int), e):
        if x <= 0: continue
        if i == int(rows[k0, 0]): h[i * n] += np.sqrt(x); continue
        m = 24; at = i * n + rng.integers(0, n, m); np.add.at(h, at, np.sqrt(x / m) * rng.choice([-1., 1.], m))
    return h
def ring(tones, secs):
    t = np.arange(int(secs * FS)) / FS; return sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + p) for f, a, d, p in tones)
def push(ms):
    """Force of two stones that meet: half a sine to the power 3/2 (Hertz)."""
    n = max(4, int(ms * FS / 1000)); return np.sin(np.pi * np.arange(n) / n) ** 1.5 / n
def stone(rng, size, hollow=False):
    """Tones of a body of a given half width, m. Solid parts bend at c h / l^2 (5600 m/s, plates a third as thick as wide); the veins sound as pipes shut at one end, 382 m/s."""
    plate = .9 * 5600 * .33 / (2 * size) * np.array([1, 1.59, 2.14, 2.65, 3.5, 4.6]); v = [(f * (1 + .04 * rng.standard_normal()), 1.5 / (i + 1) ** .8, (.05 if not hollow else .12) / (1 + .5 * i), 0) for i, f in enumerate(plate)]
    pipe = 382 / (4 * size * 1.3); v += [(pipe * m * (1 + .01 * rng.standard_normal()), a, .16 if hollow else .07, 0) for m, a in ((1, .9), (3, .45), (5, .22))]; return v
def conv(a, b): n = len(a) + len(b); k = 1 << int(np.ceil(np.log2(n))); return np.fft.irfft(np.fft.rfft(a, k) * np.fft.rfft(b, k), k)[:n]
def main():
    p, o, kind = sys.argv[1:4]; kv = {k: float(v) for k, v in (x.split('=') for x in sys.argv[4:])}; secs, slow, start = kv.get('seconds', 11), kv.get('slow', 1), kv.get('from', 0); N = int(secs * FS); mix = np.zeros((2, N + 4 * FS)); src = read(p); rng = np.random.default_rng(5)
    for j, (t, rows) in enumerate(src):
        r = np.random.default_rng(100 + j)
        if kind == 'step': dry = conv(push(.9 + .5 * r.random()), ring(stone(r, .30 + .1 * r.random()) + [(74 + 9 * r.random(), 5.0, .05, 0)], .5)) * (.7 + .5 * r.random()); grit = r.standard_normal(int(.10 * FS)) * np.exp(-np.arange(int(.10 * FS)) / (.022 * FS)); dry[:len(grit)] += .010 * grit
        else: dry = conv(push([.34, .26, .8][j % 3]), ring(stone(r, [.62, .30, 1.5][j % 3], True), 1.1))
        parts = bands(np.concatenate([dry, np.zeros(2048)]))
        if slow != 1: rows = rows.copy()
        for ear in (0, 1):
            wet = 0
            for b in range(3):
                h = way(rows, b, ear, np.random.default_rng(1000 * j + 10 * b), .002 * slow) if slow != 1 else way(rows, b, ear, np.random.default_rng(1000 * j + 10 * b)); wet = wet + conv(parts[b], h)
            i = int((t - start) * slow * FS)
            if i < 0: wet = wet[-i:]; i = 0
            n = min(len(wet), mix.shape[1] - i)
            if n > 0: mix[ear, i:i + n] += wet[:n]
    if kind == 'step' and 'chord' in kv:
        # it speaks: air pumped through its longest veins, three tones that it holds by the length of the vein, each with a slow start
        t0 = kv['chord']; t = np.arange(int(2.6 * FS)) / FS; env = np.minimum(1, t / .16) * np.exp(-np.maximum(0, t - 1.0) / .45); v = sum(a * np.sin(2 * np.pi * f * t + .25 * np.sin(2 * np.pi * 5.1 * t + f)) * (1 + .25 * np.sin(2 * np.pi * (f * .013) * t)) for f, a in ((98, 1.), (147, .8), (196, .30), (245, .5), (294, .2), (490, .10))) * env
        near = max(src, key=lambda s: s[0]); dry = bands(np.concatenate([v, np.zeros(2048)])); peak = np.abs(mix).max()
        for ear in (0, 1):
            w = sum(conv(dry[b], way(near[1], b, ear, np.random.default_rng(77 + b))) for b in range(3)); w *= .55 * peak / np.abs(w).max(); i = int(t0 * FS); n = min(len(w), mix.shape[1] - i); mix[ear, i:i + n] += w[:n]
    if kind == 'step' and 'stir' in kv:
        # plates part: many small slips of stone on stone, thick while the joints turn fastest
        a, b = kv['stir'], kv['stir'] + 3.0; n = int((b - a) * FS); r = np.random.default_rng(8); x = np.zeros(n); at = np.sort(r.beta(2, 2.6, 420)) * (n - 4000)
        for q in at.astype(int): m = 500 + r.integers(0, 1800); f = 420 * 2 ** (3 * r.random()); s = np.arange(m) / FS; x[q:q + m] += r.standard_normal() * np.sin(2 * np.pi * f * s) * np.exp(-s * f / 9)
        peak = np.abs(mix).max(); x *= .16 * peak / np.abs(x).max(); i = int(a * FS); mix[0, i:i + n] += x; mix[1, i + 11:i + 11 + n] += .9 * x
    # the stream of melt: a low unrest, never silent; brown noise between 25 and 160 Hz, stronger to the left where it runs
    f = np.fft.rfftfreq(mix.shape[1], 1 / FS); peak = np.abs(mix).max()
    for ear, g in ((0, 1.), (1, .6)): z = np.fft.rfft(np.random.default_rng(3 + ear).standard_normal(mix.shape[1])) / np.maximum(f, 25) * (1 / (1 + (f / 160) ** 4)) * (f > 18); z = np.fft.irfft(z, mix.shape[1]); z *= 1 + .5 * np.sin(2 * np.pi * .23 * np.arange(len(z)) / FS + 1); mix[ear] += .05 * g * peak * z / np.abs(z).max()
    mix = mix[:, :N]; fade = np.minimum(1, np.minimum(np.arange(N), np.arange(N)[::-1]) / (.05 * FS)); mix = np.tanh(mix / np.abs(mix).max() * 1.6) * .85 * fade
    with wave.open(o, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS); w.writeframes((mix.T * 32767).astype('<i2').tobytes())
    print(o, 'loudest at %.3f s' % (np.abs(mix).max(0).argmax() / FS), 'rms', np.sqrt((mix ** 2).mean()).round(4))
if __name__ == '__main__': main()
