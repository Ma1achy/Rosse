"""A clip: 60 years of one disc while the camera sinks from above to the edge. Every frame is built from time alone, in any order.
python clip.py <first> <last>  (frames in out/clip). Then: ffmpeg -framerate 24 -i out/clip/%03d.png ... The patterns turn at the rate
of the main planet (approximate for the others); lumps follow the true rotation at every radius."""
import sys; from sheets import *; import scenes
N, YEARS = 96, 60.0
if __name__ == '__main__':
    os.makedirs('out/clip', exist_ok=True); w, h = 720, 450; mid = None
    for n in range(int(sys.argv[1]), int(sys.argv[2])):
        if os.path.exists(f'out/clip/{n:03d}.png'): continue
        yr = YEARS * n / N; f = n / (N - 1); e = f * f * (3 - 2 * f); om = 2 * math.pi * 52.0**-1.5
        s = scenes.main(shape=(450, 112, 384), octaves=4, verbose=False, jets_t=yr * 40 / 24.0, params=dict(time=2 * math.pi * yr, rot=om * yr, inner_node=1.0 + 2 * math.pi * yr / 16, inner_tilt=0.09))
        c = Camera.orbit(20000, 25 + 61 * e, 20 + 25 * f, 480, w=w, h=h); a = s.image(c, EAGLE, passes=1, packets=1200000, seed=n + 1)
        lo, hi = (float(x) for x in open('out/clip/mid.txt').read().split()) if os.path.exists('out/clip/mid.txt') else (None, None)
        if lo is None:                                                           # one exposure for the ends, eased between them
            sc = []
            for i in (25, 86):
                b = Camera.orbit(20000, i, 20, 480, w=w // 2, h=h // 2); im = s.image(b, EAGLE, passes=1, packets=1200000); sc.append(np.percentile(V.lum(V.glare(im, share=.035)), 82))
            open('out/clip/mid.txt', 'w').write(f'{sc[0]} {sc[1]}'); lo, hi = sc
        finish('c', a, s.points, c, mid=lo**(1 - e) * hi**e, occult=scenes.OCC, keep=False, text=f'{yr:.0f} years', dist=20000).save(f'out/clip/{n:03d}.png'); print(n, flush=True)
