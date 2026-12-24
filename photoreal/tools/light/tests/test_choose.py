import sys, pathlib, os, math, subprocess, numpy as np, pytest
HERE = pathlib.Path(__file__).parents[1]; sys.path.insert(0, str(HERE))
import choose as C, film as F, tracers as T
def test_the_sun_keeps_its_path():
    p = C.path(C.Place(lat=0, decl=0), 961); assert max(e for _, e in p) > 89.5; up = [a for a, e in p[:480] if 1 < e < 80]; assert all(C.turn(a, 0) < 1 for a in up)      # equator, equal day and night: rises in the east (+x when north is +y), passes overhead
    p = C.path(C.Place(lat=60, decl=-20), 961); assert abs(max(e for _, e in p) - 10) < .1; a = max(p, key=lambda s: s[1])[0]; assert C.turn(a, 270) < 1        # winter in the north: noon at ten degrees, in the south
    assert all(C.turn(a, 270) < 90 for a, e in p if e > 0)
def test_hours_are_low_and_real():
    h = C.hours(C.Place()); assert h and all(.5 < e < 38 for _, e in h); assert any(C.turn(a, 0) < 60 for a, _ in h) and any(C.turn(a, 180) < 60 for a, _ in h)
    assert all(e <= 10.1 for _, e in C.hours(C.Place(lat=60, decl=-20))); assert any(e < 0 for _, e in C.hours(C.Place(), night=True))
def test_noon_from_the_front_is_never_proposed():
    v = dict(eye=(0, -20, 2), look=(0, 0, 2)); assert not C.fair({**v, 'sun': (270., 20.)}) and not C.fair({**v, 'sun': (0., 70.)}) and C.fair({**v, 'sun': (10., 12.)})
def ball(sun, w=160, h=100, back=.6):
    """A grey ball on a plain, lit by one sun and a soft sky, worked out in closed form."""
    v = dict(eye=(0., -30., 2.), look=(0., 0., 4.), lens=40., sun=sun, sky='clear'); e, d = C.rays(v, w, h); c = np.array([0, 0, 5.]); o = e - c; b = (d * o).sum(-1); q = b * b - (o @ o - 25); hit = q > 0; t = np.where(hit, -b - np.sqrt(np.maximum(q, 0)), 1e6); a, u = np.radians(sun); s = np.array([np.cos(a) * np.cos(u), np.sin(a) * np.cos(u), np.sin(u)]); n = (o + d * t[..., None]) / 5; m = np.where(hit, np.maximum(n @ s, 0), 0.); g = ~hit & (d[..., 2] < -.01); t = np.where(g, -2 / np.minimum(d[..., 2], -.01), t); L = np.where(hit, .2 * (m * 10 + 1) / np.pi, np.where(g, .15 * (s[2] * 10 + 1) / np.pi, back)); one = np.ones((h, w)); return v, np.repeat(L[..., None], 3, -1), np.stack([np.where(hit, m > 0, g), np.where(hit, m > 0, g), np.where(hit | g, .2, 0), t], -1).astype(float)
def test_side_light_beats_light_from_behind_the_camera():
    th = C.Thing((0, 0, 5.), 5.); r = {}
    for n, s in (('side', (10., 14.)), ('front', (-88., 14.)), ('noon', (-90., 75.))): v, l, q = ball(s); r[n] = C.score(th, v, l, q)
    assert r['side']['form'] > r['front']['form'] + .05 and r['side']['total'] > .3 and r['front']['total'] == 0 and r['noon']['total'] == 0
def test_the_lit_face_sets_the_exposure():
    th = C.Thing((0, 0, 5.), 5.); v, l, q = ball((10., 14.)); m = C.mask(th, v, q[..., 3]); assert .02 < m.mean() < .5; k, z = C.key(l, q, m, v); lit = m & (q[..., 0] > .5); assert k > 1.3 * np.exp(np.log(l[m & (q[..., 0] < .5)] @ F.LUM).mean()) and abs(np.log2(k / np.exp(np.log(l[lit] @ F.LUM).mean()))) < .3
def test_a_thing_too_small_or_cut_off_scores_low():
    v, l, q = ball((10., 14.)); a = C.score(C.Thing((0, 0, 5.), 5.), v, l, q)['frame']; v2 = {**v, 'lens': 400.}; e, d = C.rays(v2, 160, 100); assert C.score(C.Thing((0, 0, 5.), .3), v, l, q)['total'] == 0; assert a > .5
prog = os.environ.get('LIVING_DRAW') or T.OBJ + '/living-ground/draw/target/release/living-draw'
@pytest.mark.skipif(not os.path.exists(prog), reason='tracer not built')
def test_one_call_draws_and_keeps_its_choice(tmp_path):
    import picture as P
    s = str(tmp_path / 'ex.scene'); subprocess.run(['node', '--no-warnings', str(HERE / 'example.ts'), s], check=True); th = C.Thing((0, 0, 6.5), 9., box=(3.6, 3.6, 7.5), eye=(24., -18., 1.8), look=(0., 0., 6.), lens=40.); r = [P.picture(T.Living(s, {}, -1.), th, str(tmp_path / n), C.Place(weathers=('clear', 'broken')), (160, 100), 2, say=None)[0] for n in 'ab']
    assert r[0]['sun'] == r[1]['sun'] and r[0]['total'] > .4 and C.fair(r[0]) and (tmp_path / 'a.png').read_bytes() == (tmp_path / 'b.png').read_bytes()
@pytest.mark.skipif(not os.path.exists(prog), reason='tracer not built')
def test_lamps_light_what_is_near_and_nothing_else(tmp_path):
    """Asking a lamp must give, on the mean, what paths find that hit it by luck (off 11). Means, not medians: luck is a few bright dots."""
    s = str(tmp_path / 'ex.scene'); subprocess.run(['node', '--no-warnings', str(HERE / 'example.ts'), s], check=True); t = T.Living(s, {}, -1.); v = dict(eye=(-6., -16., 2.), look=(-1.6, 0., 3.), lens=28., sun=(100., -4.), sky='clear'); draw = lambda n, m: t.draw([v], 120, 75, n, {'clean': 0, **m})[0]
    (on, q), (off, _), (luck, _) = draw(24, {}), draw(24, {'off': 10}), draw(500, {'off': 11}); e, d = C.rays(v, 120, 75); far = np.linalg.norm(e + d * q[..., 3:4] - np.array([-1.6, -3.4, 3.2]), axis=-1); ring = (far > 1.4) & (far < 5); sky = q[..., 3] > 1e5; m = lambda a, k: float((a[k] @ F.LUM).mean())
    assert m(on, ring) > 3 * m(off, ring) and abs(m(on, ring) / m(luck, ring) - 1) < .08 and abs(m(on, sky) / m(off, sky) - 1) < .02
