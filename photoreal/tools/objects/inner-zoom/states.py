"""Hydrogen: its exact states, and the bond. states.py <out> [w]"""
import math, os, sys
import numpy as np
import dense, label
from quartz import ink
B = dense.BOHR if hasattr(dense, 'BOHR') else .529177210903
def seen(f, field, W, H, deep, n=70, tilt=.35):
    """|psi|^2 added up along the line of sight. field in bohr."""
    x, y = np.meshgrid((np.arange(W) + .5 - W / 2) * field / W, (H / 2 - np.arange(H) - .5) * field / W); c, s = math.cos(tilt), math.sin(tilt); out = np.zeros((H, W))
    for z in (np.arange(n) + .5 - n / 2) * 2 * deep / n: out += f(x, y * s + z * c, y * c - z * s) ** 2
    return out * 2 * deep / n
def cut(f, field, W, H):
    """|psi|^2 on the plane through the middle, upright axis up: a node is truly black here."""
    x, y = np.meshgrid((np.arange(W) + .5 - W / 2) * field / W, (H / 2 - np.arange(H) - .5) * field / W); return f(x, 0 * x + 1e-9, y) ** 2
def main(out, w=620):
    h = int(w * .75); L = []; S = [((1, 0, 0), 7, '1s'), ((2, 0, 0), 20, '2s'), ((2, 1, 0), 18, '2p'), ((3, 1, 0), 36, '3p'), ((3, 2, 0), 36, '3d, m = 0'), ((3, 2, 1), 34, '3d, m = 1'), ((4, 2, 1), 60, '4d, m = 1'), ((4, 3, 0), 56, '4f, m = 0'), ((5, 3, 2), 88, '5f, m = 2')]
    for q, f, name in S: a = cut(lambda x, y, z: dense.orbital(*q, x, y, z), f * 1.42, w, h); a = a ** .36; L.append(label.label(ink(a, np.percentile(a, 99.6)), f * 1.42 * .529177e-10, 'drawn: |ψ|², exact', 'hydrogen ' + name + ', a cut through the middle'))
    m = dense.H2plus(g=1); a = seen(lambda x, y, z: m(x, z, y), 9, w, h, 5, tilt=math.pi / 2); one = seen(lambda x, y, z: dense.orbital(1, 0, 0, x, y, z), 9, w, h, 5); L.append(label.label(ink(a ** .42), 9 * .529177e-10, 'drawn: |ψ|², exact', f'one electron holds two protons (H2+), {-(m.E + .5) * 27.2114:.2f} eV'))
    m2 = dense.H2plus(g=0) if False else None; sh = lambda s: seen(lambda x, y, z: dense.orbital(1, 0, 0, x - s, y, z), 9, w, h, 5); d = a - .5 * (sh(1.) + sh(-1.)); t = np.clip(d / np.percentile(np.abs(d), 99), -1, 1); c = np.where(t[..., None] > 0, np.array([.97, .96, .93]) + (np.array([.72, .28, .12]) - np.array([.97, .96, .93])) * np.abs(t)[..., None] ** .7, np.array([.97, .96, .93]) + (np.array([.10, .30, .55]) - np.array([.97, .96, .93])) * np.abs(t)[..., None] ** .7); L.append(label.label(c, 9 * .529177e-10, 'drawn: gain and loss, exact', 'the bond: charge drawn in to and between the protons (red), from the sides (blue)')); label.names(L[-1], [(0, 1, 'p'), (0, -1, 'p')], 9)
    P = np.array([[-.7, 0, 0], [.7, 0, 0]]) ; r = np.linspace(.2, 6, 60)
    a = dense.nucleus('H', 4., w, h); L.append(label.label(ink(a), 4e-15, 'drawn: charge, as measured by scattered electrons', 'the proton in the middle, 60 000 times smaller')); label.grid(L, 4).save(os.path.join(out, 'hydrogen.png'))
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 480)
