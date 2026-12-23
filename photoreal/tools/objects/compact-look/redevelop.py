"""Develop saved linear pictures again with the present film and settings: `python redevelop.py DIR names`. Only for scenes in scenes2.py."""
from scenes2 import *
if __name__ == '__main__':
    o = sys.argv[1]
    for n in sys.argv[2:]:
        im = np.load('%s/%s.npz' % (o, n))['rgb'].astype(float); fov = {'hole_near': 50, 'hole_eye': 50, 'hole_ring': 40, 'hole_skim': 70}.get(n)
        if fov: stops, wb, note = {'hole_near': 2.0, 'hole_eye': .7, 'hole_ring': 2.2, 'hole_skim': 1.9}[n], None, HOLE[n]; c = Camera((1, 0, 0), fov=fov, w=im.shape[1], h=im.shape[0])
        else: _, c, wt, stops, wb, note = VIEWS[n]; c = c()
        D.save('%s/%s.png' % (o, n), show(im, 1., stops, wb, c), note)
