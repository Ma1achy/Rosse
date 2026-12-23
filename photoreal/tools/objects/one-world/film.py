"""film.py keep BASE...: compose frames, store them as half floats with a scale, drop the parts. film.py develop DIR [fps]: expose, develop, encode."""
import glob, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from develop import *
from compose import compose
from picture import meter

def keep(b):
    x, d, _ = compose(b); np.save(b + '.npy', x.astype('f4'))
    for e in ('.sky.f32', '.gnd.f32', '.stars.f32', '.anchor.f32', '.txt', '.json', '.discs.json'):
        if os.path.exists(b + e): os.remove(b + e)
def one(a):
    f, e, i = a; Image.fromarray(develop(np.load(f), e, seed=i)).save(f.replace('.npy', '.png'))
def exposures(files, slow):
    """The eye's setting per frame: what each frame asks for, followed at a limited pace, a little ahead as a camera operator would."""
    with ProcessPoolExecutor(4) as ex: want = np.log(np.array(list(ex.map(ask, files))))
    k = int(3 * slow); w = np.exp(-.5 * (np.arange(-k, k + 1) / slow) ** 2); return np.exp(np.convolve(np.pad(want, k, mode='edge'), w / w.sum(), 'valid')), np.exp(want)
def ask(f): return meter(np.load(f))
if __name__ == '__main__':
    if sys.argv[1] == 'keep':
        with ProcessPoolExecutor(4) as ex: list(ex.map(keep, sys.argv[2:]))
    else:
        d = sys.argv[2]; fps = sys.argv[3] if len(sys.argv) > 3 else '24'; F = sorted(glob.glob(d + '/c*.npy')); e, w = exposures(F, 6 * len(F) / 360); np.savetxt(d + '/exposure.txt', np.stack([e, w], 1))
        with ProcessPoolExecutor(4) as ex: list(ex.map(one, zip(F, e, range(len(F)))))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', fps, '-pattern_type', 'glob', '-i', d + '/c*.png', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', d + '/journey.mp4'], check=True); print(len(F), 'frames')
