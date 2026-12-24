"""python sheet_kin.py size: the designed bloom, eight relatives, and one mix with another design."""
import sys; from arc import *; from sheet_star import label; from PIL import Image
R = json.load(open(os.path.join(HERE, 'records', 'blooms.json'))); rg = R['ranges']; A, B = R['blooms']['bloom'], R['blooms']['laced']; rows = [('the designed bloom', A)]
for i in range(1, 9): g = np.random.default_rng([i, 4]); rows.append((f'relative, seed {i}', {'seed': 100 + i, **{k: float(np.clip(A[k] + .30 * g.normal() * (v[1] - v[0]), *v)) for k, v in rg.items()}}))
rows.append(('half bloom, half laced', {'seed': 14, **{k: (A[k] + B[k]) / 2 for k in rg}})); z = int(sys.argv[1]); L = sun(); cam = Camera(unit(np.array([1, .2, .30])) * 9, fov=14.5, w=z, h=z, ss=2); ph = L.photosphere(cam)[..., :3]; ims = []
for n, r in rows:
    q = {k: r[k] for k in ('seed', 'stir', 'soft', 'thick', 'rot')}; im = Image.fromarray((D.develop(ph * Mat(L, r['cover'], n=16000, **q).view(cam)[..., :1], 1.75, L.white.max(), cam.deg, 1.).clip(0, 1) * 255).astype(np.uint8)); label(im, (z // 40, z // 40), f"{n}\ncover {r['cover'] * 100:.0f} %, stir {r['stir']:.2f}", z // 26); ims.append(np.asarray(im))
Image.fromarray(np.concatenate([np.concatenate(ims[:5], 1), np.concatenate(ims[5:], 1)])).save(OUT + '/bloom-kin.png')
