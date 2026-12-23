import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np, foot, wind as W, render as R, light as L
A = foot.storm_arcs(W.substorm(420., 0.), 5)
def test_flow_is_incompressible():
    a = A[0]; T = foot._rows(a, 420., 1., 1, -200., 400); v = lambda x, y: np.array(foot._vel(x, y, T, 0, -200., a)); e = .01; y0 = foot.wander(3., a, 420.)
    for x, y in ((3.2, 2.), (17.3, -4.), (-31.4, 6.)):
        J = np.array([(v(x + e, y0 + y) - v(x - e, y0 + y)) / 2 / e, (v(x, y0 + y + e) - v(x, y0 + y - e)) / 2 / e]); assert abs(J[0, 0] + J[1, 1]) < .35 * np.abs(J).max()   # slow change along the arc and the fading edge break it a little
def test_same_time_same_map():
    f = lambda: foot.fill(120, 100, -12., -60., .25, A, 420., (3., -60, 45, .3), (4., 8., 30., .3), .2, 4); assert np.array_equal(f(), f())
def test_folds_wind_counterclockwise():
    """Seen from below in the north (x east, y poleward, looked at from under: mirror), i.e. clockwise vorticity seen from above is wrong."""
    a = A[0].copy(); a[13] = 0; T = foot._rows(a, 420., 1., 1, -200., 400); w = 0.
    for x in np.linspace(-100, 100, 81):
        y = foot.wander(x, a, 420.); e = .3; w += (foot._vel(x + e, y, T, 0, -200., a)[1] - foot._vel(x - e, y, T, 0, -200., a)[1] - foot._vel(x, y + e, T, 0, -200., a)[0] + foot._vel(x, y - e, T, 0, -200., a)[0]) / 2 / e
    assert w < 0                                                                        # clockwise from above = counter-clockwise from the ground
class Even:
    """A sheet of light with the same flux everywhere."""
    def __init__(s, tab, flux=10., keV=4.):
        s.tab, s.tilt = tab, 0.; M = np.zeros((400, 400, 4), np.float32); M[..., 0] = flux; M[..., 1] = flux * np.log2(keV); s.lv = [(-1000., -1000., 5., M)]; s.sm = [-1000., -1000., 50., np.zeros((40, 40, 2), np.float32)]; s.skip = [np.zeros((50, 50), np.float32)]
def test_even_sheet_overhead():
    """Straight up, the march must give the column brightness of the light tables."""
    T = R.tables(); I = R.sky(Even(T), (0, 0, 0), np.array([[0, 0, 1.]]), pixel=1e-6, step=.1)[0] - T['glow'].sum(0) * 0; hs = R.hgrid(); want = np.trapezoid(T['arc'][12], hs, axis=0) * 10; bg = R.sky(Even(T, 0.), (0, 0, 0), np.array([[0, 0, 1.]]), pixel=1e-6)[0]; assert np.allclose(I[1] - bg[1], want[1], rtol=.02)
    kR = 10 * L.rayleighs(L.profile_table([4.])[0])[0, 0] / 1e3; assert abs(want[1] / (kR * L.line_colours([.5577])[0, 1]) - 1.05) < .1        # green is about 95 % of the light
def test_light_is_kept_far_away():
    """Average of small pixels equals the big pixel they make up: brightness is linear in the map, so mean over a block is exact when the map is averaged."""
    M = foot.fill(256, 256, -32., -92., .25, A, 420., (0., 0., 1., 0.), (0., 8., 30., 0.), 0., 1, False); m = M.reshape(64, 4, 64, 4, 4).mean((1, 3)); assert np.allclose(m.sum((0, 1)) * 16, M.sum((0, 1)), rtol=1e-4)
