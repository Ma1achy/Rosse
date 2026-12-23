"""Three settings side by side: reference, default, cheap. Error is against the reference; cost is counted, not a GPU timing."""
import sys; from sheets import *; import scenes
SET = dict(reference=((600, 144, 512), 0.5, 3), default=((600, 144, 512), 1.0, 1), cheap=((300, 96, 256), 1.5, 1))
if __name__ == '__main__':
    ims = []; diff = []; ref = {}
    for name, (sh, q, n) in SET.items():
        s = scenes.main(shape=sh, verbose=False, glow=[]); row = []
        for inc in (52, 87):
            c = Camera.orbit(20000, inc, 20, 480, w=800, h=500); a = s.image(c, EAGLE, passes=n, q=q, stars=False); steps = s.steps; L = V.lum(a); ref.setdefault(inc, a)
            from scipy.ndimage import gaussian_filter
            R = V.lum(ref[inc]); ok = R > np.percentile(R, 50); e = np.abs(gaussian_filter(L, 1.5) / gaussian_filter(R, 1.5) - 1)[ok]
            print(f'{name:9s} {inc} deg: {steps:.0f} steps a pixel, grid {np.prod(sh) * 8 / 2**20:.0f} MB at 16 bit; error median {100 * np.median(e):.1f} %, worst 5 % {100 * np.percentile(e, 95):.0f} %', flush=True)
            row.append(finish('s', a, [], c, mid=np.percentile(V.lum(ref[inc]), 82), keep=False, text=f'{name}, {inc} degrees', sub=f'{steps:.0f} steps a pixel'))
            if name != 'reference':
                d = np.clip(0.5 + 30 * (a - ref[inc]) / np.percentile(V.lum(ref[inc]), 99), 0, 1)
                diff.append(label(Image.fromarray((d * 255).astype('u1')), f'{name} minus reference, {inc} degrees, contrast raised', 'grey = no difference'))
        ims += row
    save(tile(ims, 2), 'speed.png'); save(tile(diff, 2), 'speed-difference.png')
