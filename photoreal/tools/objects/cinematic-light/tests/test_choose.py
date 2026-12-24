import sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import choose as C
def scene(tmp, lum, dep, alb=.2):
    h, w = lum.shape; a = np.zeros((h, w, 4), '<f4'); a[..., :3] = lum[..., None]; a[..., 3] = dep; q = np.zeros((h, w, 4), '<f4'); q[..., 0] = .4; q[..., 2] = alb; q[..., 3] = dep; b = np.array([w, h], '<u4').tobytes(); f = str(tmp / 'x.raw'); open(f, 'wb').write(b + np.ones(9, '<f4').tobytes() + a.tobytes()); open(f + '.aov', 'wb').write(b + q.tobytes()); return C.score(f)
def parts():
    h, w = C.H, C.W; dep = np.full((h, w), 5.); dep[:80] = 60; dep[:45] = 1e6; return h, w, dep
def test_side_light_beats_flat_light(tmp_path):
    h, w, dep = parts(); flat = np.ones((h, w)); flat[:45] = 2; side = flat.copy(); x = np.arange(w); side[45:] *= np.where(np.sin(x / 7.) > 0, 2.5, .15)[None]; assert scene(tmp_path, side, dep)['shape'] > scene(tmp_path, flat, dep)['shape'] + .3
def test_one_subject_beats_many(tmp_path):
    h, w, dep = parts(); g = np.random.default_rng(0); base = np.full((h, w), .3); one = base.copy(); one[50:72, 120:134] = 5; many = base * np.exp(g.normal(0, 1, (h // 6, w // 6)).repeat(6, 0).repeat(6, 1)); assert scene(tmp_path, one, dep)['subject'] > scene(tmp_path, many, dep)['subject'] + .2
def test_three_planes_beat_one(tmp_path):
    h, w, dep = parts(); y = np.where(dep < 9, .1, np.where(dep < 160, .5, 2.)); assert scene(tmp_path, y, dep)['depth'] > scene(tmp_path, y, np.full((h, w), 60.))['depth'] + .2
