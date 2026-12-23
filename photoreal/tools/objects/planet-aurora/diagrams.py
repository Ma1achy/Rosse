"""Checks: field lines of every preset, and Earth's oval in other bands. usage: python diagrams.py outdir"""
import sys, numpy as np, field as F, wind as W, globe as Q
import matplotlib; matplotlib.use('Agg'); import matplotlib.colors, matplotlib.pyplot as plt
def lines(o):
    cases = [('Earth', 'earth', 2., 11), ('Mercury', 'mercury', 14., 3), ('Jupiter', 'jupiter', .08, 9), ('Saturn', 'saturn', .025, 9), ('Uranus', 'uranus', .006, 9), ('Neptune', 'neptune', .0024, 9), ('Ganymede', 'ganymede', None, 3), ('Mars (crust only)', None, 1., 1.7)]
    fig, ax = plt.subplots(2, 4, figsize=(20, 10.6), facecolor='#0b0d12')
    for a, (name, key, p, ext) in zip(ax.flat, cases):
        cr = F.NOCR; g, h = F.PRESETS[key] if key else (np.zeros((2, 2)), np.zeros((2, 2)))
        if not key: cr = F.crust(4)
        d = F.dipole(g, h) if key else np.array([0, 0, 1.]); phi = np.arctan2(d[1], d[0]) if np.hypot(d[0], d[1]) > 1 else (0. if key else np.radians(250)); e1 = np.array([np.cos(phi), np.sin(phi), 0.]); note = ''
        for th in np.linspace(0, 2*np.pi, 73 if key else 241)[:-1]:
            s = np.sin(th) * e1 + np.cos(th) * np.array([0, 0, 1.]); L = F.line(s * 1.001, g, h, cr, rstop=1., rmax=ext * 2.5, eps=.02 if key else .008); far = np.linalg.norm(L, axis=1).max(); a.plot(L @ e1, L[:, 2], lw=.9, color='#e8a33d' if far > ext * 1.6 else '#5fb3d9')
        a.add_patch(plt.Circle((0, 0), 1, color='#8d939e', zorder=3)); a.plot([0, 0], [-1.35, 1.35], color='w', lw=1.2, zorder=4)
        if key and p: r = W.magnetopause(np.linalg.norm(d), dict(pdyn=p), inner=0.); note = f'tilt {F.tilt(g, h):.1f} deg, off centre {np.linalg.norm(F.offset(g, h)):.2f} R\nwind stands off at {r:.0f} R' if r >= 3 else f'tilt {F.tilt(g, h):.1f} deg, off centre {np.linalg.norm(F.offset(g, h)):.2f} R\nwind stands off at {r:.1f} R'
        elif key: note = f'tilt {F.tilt(g, h):.1f} deg; sits inside Jupiter\'s field'
        else: note = 'buried, magnetised rock; no core field'
        a.set(xlim=(-ext, ext), ylim=(-ext, ext), aspect='equal', facecolor='#0b0d12'); a.set_xticks([]); a.set_yticks([]); a.set_title(name, color='w', fontsize=15, loc='left'); a.text(.02, .02, note, color='#c9ced8', transform=a.transAxes, fontsize=11, va='bottom')
        for q in a.spines.values(): q.set_visible(False)
    fig.suptitle('Field lines in the plane of the spin axis (white) and the magnetic axis. Blue lines close, amber lines go far out. Planet radius = grey disc.', color='#c9ced8', fontsize=13, x=.01, ha='left'); fig.tight_layout(); fig.savefig(f'{o}/field-lines.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
def bands(o):
    """One storm oval from above the pole in five bands. Radio starts high above: f = 28 B kHz (B in microtesla), so each height sings one note."""
    g, h = F.PRESETS['earth']; b = dict(g=g, h=h, R=6371.); st = np.array([.3, .9, -.4]); st /= np.linalg.norm(st); M, _, _ = Q.oval_map(b, st, W.substorm(1500., 0.), 7, colat=24., width=8., flux=60., energy=6., t=1500.); n = 1000; y, x = np.mgrid[1:-1:n*1j, -1:1:n*1j] * .56; z = np.sqrt(np.maximum(1 - x*x - y*y, 0)); lon, lat = np.arctan2(x, -y) % (2*np.pi) - np.radians(75), np.arcsin(z); f, E = Q.bil(M[..., 0], lon % (2*np.pi), lat), 2**Q.bil(M[..., 1], lon % (2*np.pi), lat)
    Eg = np.array([1., 2, 4, 8, 16, 32]); import light as L; P, _ = L.profile_table(Eg); gR = np.interp(E, Eg, L.rayleighs(P[:, 0]) * 1e-3); rR = np.interp(E, Eg, L.rayleighs(P[:, 1]) * 1e-3)
    lbh = f * .11 * np.exp(-E / 25); ox = f * .30 / (1 + E / 2.5); xr = f * 1.0 * E**1.0 * 1.6e-5 * 1e3                                       # LBH and 135.6 nm: about 0.1-0.3 kR per mW/m^2; X-ray efficiency 0.8e-5 E(keV) (PRIOR)
    from scipy.ndimage import gaussian_filter as gf
    P5 = [('Green 557.7 nm (kR)', f * gR, 100), ('Red 630.0 nm (kR)', gf(f * rR, 3), 10), ('Far ultraviolet, O 135.6 nm (kR)', ox, 12), ('Far ultraviolet, N2 LBH (kR)', lbh, 6), ('X-ray (uW/m2 emitted)', gf(xr, 4), 8)]; fig, ax = plt.subplots(1, 5, figsize=(25, 5.9), facecolor='#0b0d12')
    for a, (t, v, top) in zip(ax, P5): im = a.imshow(np.where(z > 0, v, np.nan), cmap='magma', norm=matplotlib.colors.PowerNorm(.5, 0, np.percentile(v[v > .02 * v.max()], 97))); a.set_title(t, color='w', fontsize=13, loc='left'); a.axis('off'); c = fig.colorbar(im, ax=a, fraction=.045, pad=.02); c.ax.tick_params(colors='#c9ced8')
    fig.tight_layout(); fig.text(.5, .01, 'square-root colour scales', color='#c9ced8', ha='center'); fig.savefig(f'{o}/bands.png', dpi=100, facecolor=fig.get_facecolor()); r = np.linspace(1.3, 4, 5); print('radio notes (kHz) at', r.round(1), 'radii on an auroral line:', (28 * 58. * (1 / r)**3).round())
if __name__ == '__main__': lines(sys.argv[1]); bands(sys.argv[1])
