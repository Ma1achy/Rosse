"""The planet model against measurements: Galileo probe numbers are SECONDHAND (document, section 1)."""
import os, sys
import numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import model as M
from dataclasses import replace
@pytest.fixture(scope='module')
def J(): return M.Model(M.WORLDS['jupiter'])
def test_temperature_curve(J):
    T = lambda p: np.interp(p, J.p, J.T); assert abs(T(1.) - 166.1) < 2; assert abs(T(22.) - 428) < 12; assert 100 < T(.1) < 125
def test_probe_depth(J):
    """133 km from 1 to 22 bar, where the probe fell: gravity there, with the planet's turning, is 23.1 m/s2 and not the mean 24.8."""
    m = M.Model(replace(M.WORLDS['jupiter'], rec=replace(M.WORLDS['jupiter'].rec, gravity=23.1))); assert abs(np.interp(22., m.p, m.z) + 133) < 6
def test_deck_pressures(J):
    p = [d.p for d in J.decks]; assert .6 < p[0] < .85 and 1.8 < p[1] < 3. and 4.5 < p[2] < 8.; s = [d.p for d in M.Model(M.WORLDS['saturn']).decks]; assert 1.4 < s[0] < 2.2 and 4.5 < s[1] < 7.5 and 10 < s[2] < 20
    n = M.Model(M.WORLDS['neptune']).decks; assert n[0].name == 'CH4' and 1. < n[0].p < 2.5
def test_first_deck_depth(J): assert 8 < J.decks[0].tau < 25
def test_updraught(J): assert 60 < J.decks[2].rise < 200 and J.decks[0].rise < 40
def test_blue_goes_first_by_scattering(J):
    k = np.argmin(abs(J.p - 5)); assert J.sca[k, 1] > 2.3 * J.sca[k, 4] > 4 * J.sca[k, 7]
def test_methane_takes_red():
    n = M.Model(M.WORLDS['neptune']); k = np.argmin(abs(n.p - 5)); own = n.abs - M.RAMAN * n.sca; assert own[k, 7] > 20 * own[k, 2]
@pytest.mark.parametrize('w', list(M.WORLDS))
def test_any_giant(w):
    m = M.Model(M.WORLDS[w]); assert len(m.decks) >= 1; z = [d.z for d in m.decks]; assert z == sorted(z, reverse=True); t = m.table(m.z[-1], (m.z[0] - m.z[-1]) / 400, 401); assert np.isfinite(t).all() and (t[:, :48] >= 0).all()
def test_no_horizon_deep_down(J):
    """Below some depth a level ray bends more than the planet curves."""
    q = -np.gradient(J.nu, J.z) * J.R; p = J.p[np.argmax(q > 1)]; assert 5 < p < 15
