import sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import film as D
F = D.Film
def test_middle_grey_stays_and_curve_rises():
    y = np.geomspace(1e-5, 20, 4000); t = D.tone(y, F()); assert (np.diff(t) >= 0).all(); assert abs(D.tone(np.array([.18]), F())[0] - .18) < 1e-6
def test_white_and_black_are_reached():
    assert D.tone(np.array([.18 * 2 ** 5.5]), F())[0] > .999; assert D.screen(D.tone(np.array([.18 * 2 ** -5.0]), F()))[0] < .03; assert D.screen(D.tone(np.array([.18 * 2 ** -3.0]), F()))[0] > .06   # five stops down is black, three still has detail
def test_hue_is_held_through_the_curve():
    g = np.random.default_rng(0); x = g.uniform(.05, 1, (40, 40, 3)); hue = lambda v: np.arctan2(v[..., 2], v[..., 1])
    for e in (.1, .5, 2, 6):
        o = D.curve(x * e, F()); v = D.oklab(o); c = np.hypot(v[..., 1], v[..., 2]); d = np.angle(np.exp(1j * (hue(v) - hue(D.oklab(x))))); assert np.degrees(np.abs(d[c > .02])).max() < 1.0
def test_old_curve_does_not_hold_hue():     # why it was changed: orange light turns yellow
    sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / 'objects/living-ground')); x = np.array([1., .45, .1]); hue = lambda v: np.degrees(np.arctan2(*D.oklab(v)[[2, 1]])); q = 6 * x; old = np.where(q < .3, q, .3 + .7 * (1 - np.exp(-(q - .3) / .7))); new = D.curve(q[None, None], F())[0, 0]; assert abs(hue(old) - hue(x)) > 5 and abs(hue(new) - hue(x)) < 1.
def test_grey_stays_grey_and_colour_fades_to_white():
    o = D.curve(np.full((2, 2, 3), .4), F()); assert np.ptp(o) < 1e-3; o = D.curve(np.array([[[1., .5, .2]]]) * 40, F())[0, 0]; assert o.min() > .85
def test_lens_moves_light_and_keeps_its_sum():
    a = np.zeros((90, 140, 3)); a[45, 70] = 1000; o = D.lens(a, F(glare=.03, halation=.01)); assert np.allclose(o.sum((0, 1)), 1000, rtol=2e-3); assert o[45, 70, 2] < 990 and o[45, 70, 0] < o[45, 70, 2]
def test_halation_is_red_and_close():
    a = np.zeros((60, 1600, 3)); a[30, 800] = 1000; o = D.lens(a, F(glare=.012, halation=.01)); assert o[30, 806, 0] > 1.3 * o[30, 806, 2]; assert abs(o[30, 1100, 0] / o[30, 1100, 2] - 1) < .1
def test_exposure_puts_the_metered_box_on_its_zone():
    a = np.full((100, 100, 3), .01); a[40:60, 40:60] = 3.; assert abs(3 * D.exposure(a, F(meter=(.42, .42, .58, .58))) - .18) < 1e-6; assert abs(3 * D.exposure(a, F(meter=(.42, .42, .58, .58), zone=1)) - .36) < 1e-6
def test_shade_is_not_metered():     # adding more shade round the subject must not brighten the picture
    a = np.full((100, 100, 3), 2.); b = a.copy(); b[:60] = .05; assert abs(D.exposure(a, F()) / D.exposure(b, F()) - 1) < 1e-6
def test_white_is_fixed_evening_stays_warm():
    a = np.ones((60, 60, 3)) * np.array([1., .5, .2]); r = D.develop(a, F(glare=0, halation=0, grain=0), spots=False); m = r.reshape(-1, 3).mean(0); assert m[0] > 1.5 * m[2]
def test_shadow_setting_is_off():
    assert F().lift == 0
def test_grain_leaves_the_mean():
    v = np.full((200, 200, 3), .46); o = D.grain(v, F()); assert abs(o.mean() - .46) < 2e-3; assert .002 < o.std() < .02; assert np.allclose(D.grain(v * 0, F()), 0)
def test_small_table_stands_for_the_curve():
    import lut; m, w = lut.error(lut.bake(33)); assert m * 255 < 1. and w * 255 < 12
