"""Numbers from linear pictures. python3 measure.py albedo FULL.lin DIST_KM FOV_DEG [R]: geometric albedo in red, green, blue of a disc seen with the star behind the camera."""
import sys, numpy as np
from develop import load
E = 133100.
def albedo(L, dist, fov, R=6371.):
    h, w = L.shape[:2]; k = np.tan(np.radians(fov / 2)) * 2 / w; y, x = np.indices((h, w)); u = (x + .5 - w / 2) * k; v = (y + .5 - h / 2) * k; om = k * k / (1 + u * u + v * v)**1.5; F = (L[..., :3] * om[..., None]).sum((0, 1)); return np.pi * F / (E * np.pi * (R / dist)**2)
if __name__ == '__main__':
    L = load(sys.argv[2]); a = albedo(L, float(sys.argv[3]), float(sys.argv[4]), *(float(x) for x in sys.argv[5:6])); print('geometric albedo r g b', a.round(3), 'visual', round(float(a @ [.2126, .7152, .0722]), 3))
