"""Ten seconds from outside the nebula, through its cage, to the pulsar; and the check for flicker. 300 frames at 30 a second.
`python flight4.py OUT render START STEP [COUNT]` draws every STEP-th frame from START; `python flight4.py OUT film` joins them; `python flight4.py OUT check` measures jumps. FW = width."""
import os, sys
os.environ.setdefault('W', os.environ.get('FW', '960'))
from web import *
N = 300
side = LK.unit(np.cross(VIEW, MJ_)); KEYS = np.array([VIEW * 4.2, VIEW * 2.7 + side * .15, VIEW * 1.65 + side * .22 + MJ_ * .08, VIEW * 1.05 + side * .20 + MJ_ * .12, VIEW * .68 + side * .16 + MJ_ * .12, VIEW * .42 + side * .10 + MJ_ * .10, VIEW * .25 + side * .05 + MJ_ * .09]); LOOK = np.array([[0, 0, 0.]] * 7)


def smoothpath(K, u):
    from scipy.interpolate import CubicSpline
    return CubicSpline(np.linspace(0, 1, len(K)), K, bc_type='clamped')(u)


def frame(i, linear=False):
    u = i / (N - 1); c = at(smoothpath(KEYS, u), smoothpath(LOOK, u), 46. + 14 * u); im = crab_light(c, t=i / 30 * .05, lens=(.07, .26)) + background(c, .35) + star_image(c, I_PSR, np.linalg.norm(c.eye) * R_NEB / 100); stops = .6 - 1.1 * min(1., max(0., (u - .25) / .5))
    return show3(im, SB_NEB, stops, None, c)


def jumps(f):
    """Second difference in time of three frames in a row, against the motion between them: a pop shows as a second difference as large as the first. Returns mean, and the 99.9th percentile, in shares of full scale."""
    a, b, c = f; d2 = np.abs(a - 2 * b + c).mean(-1); d1 = np.maximum(np.abs(c - a).mean(-1) / 2, 0); return d2.mean(), np.quantile(d2, .999), d1.mean()


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    if sys.argv[2] == 'render':
        for i in range(int(sys.argv[3]), N, int(sys.argv[4]))[:int(sys.argv[5]) if len(sys.argv) > 5 else None]:
            f = '%s/f%03d.png' % (o, i)
            if not os.path.exists(f): t = time.time(); D.save(f, frame(i)); print(i, '%.1fs' % (time.time() - t), flush=True)
    elif sys.argv[2] == 'film': import subprocess; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', o + '/f%03d.png', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', sys.argv[3]], check=True)
    else:
        from PIL import Image
        L = lambda i: np.asarray(Image.open('%s/f%03d.png' % (o, i)).convert('RGB')).astype(np.float32) / 255; r = []; a, b = L(0), L(1)
        for i in range(2, N): c = L(i); r.append(jumps((a, b, c))); a, b = b, c
        r = np.array(r); med = np.array([np.median(r[max(0, k - 7):k + 8, 0]) for k in range(len(r))]); np.save(o + '/jumps.npy', r); w = np.argsort(-(r[:, 0] / med))[:6]; print('second difference: median %.4f, worst %.4f' % (np.median(r[:, 0]), r[:, 0].max())); print('largest against its neighbours:', [(int(k + 1), round(float(r[k, 0] / med[k]), 2)) for k in w])
