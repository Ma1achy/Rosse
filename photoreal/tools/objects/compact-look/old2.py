"""Bursts and flares of the first pass, developed with this pass's glare and film. `python old2.py OUT [names]`."""
from scenes2 import *
import ns_scenes as NS
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or ['burst_1', 'burst_2', 'swell', 'flare']: t = time.time(); im, w, note = getattr(NS, n)(); D.save('%s/%s.png' % (o, n), show(im, w, 1.6, None, NS.cam((6.4, 0, 0), 40)), note); np.savez_compressed('%s/%s.npz' % (o, n), rgb=(im / w).clip(0, 6e4).astype(np.float16)); print(n, '%.0fs' % (time.time() - t), flush=True)
