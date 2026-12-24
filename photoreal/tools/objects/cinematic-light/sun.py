"""Puts the sun's disc and true stars into a linear picture from orbit: sun.py in.lin out.npy fov pitch head el az   (degrees, as given to ../planet-clouds; heights and directions at the point below the camera)"""
import sys, numpy as np
import develop as D
a, m = D.load(sys.argv[1]); h, w = a.shape[:2]; fov, pitch, head, el, az = (np.radians(float(v)) for v in sys.argv[3:8]); clear = m['clear']
d = lambda e, z: np.array([np.sin(z) * np.cos(e), np.cos(z) * np.cos(e), np.sin(e)]); F = d(pitch, head); R = np.array([np.cos(head), -np.sin(head), 0]); U = np.cross(R, F); s = d(el, az); t = np.tan(fov / 2)
x, y = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * t, (h / 2 - np.arange(h) - .5) * 2 / w * t); px = 2 * t / w; z = s @ F; r = np.hypot(x - s @ R / z, y - s @ U / z) / .00465; disc = np.clip((1 - r) * .00465 / px + .5, 0, 1); mu = np.sqrt(np.clip(1 - r * r, 0, 1)); L = 1.6e9 * (1 - .6 * (1 - mu)) / .8     # cd/m2, PRIOR; darker to the rim
o = a + (disc * L * clear)[..., None]; print('sun at', round((s @ R / z / t + 1) / 2 * w), round(h / 2 - s @ U / z / t * w / 2), 'of', w, h, 'sky clear there', clear[min(h - 1, max(0, int(h / 2 - s @ U / z / t * w / 2))), min(w - 1, max(0, int((s @ R / z / t + 1) / 2 * w)))]); np.save(sys.argv[2], o.astype(np.float32))
