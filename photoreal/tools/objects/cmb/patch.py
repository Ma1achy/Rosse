"""A deep patch taken from the shared field at every scale, nothing random.

python patch.py T|E|L  -> cache/patch_*.npy  (1920 x 1080, 16 x 9 degrees)"""
import os
import sys
import time
import numpy as np
import boltzmann as bz
import sky
import sheets

CENTER, W, H, DEG = (1, 0.3, 0.2), 960, 540, 16.0

if __name__ == "__main__":
    t0 = time.time()
    say = lambda s: print(f"{time.time() - t0:6.0f} s {s}", flush=True)
    D, _ = sheets.patch_dirs(CENTER, W, H, DEG)
    fn = {"T": sky.temperature, "E": sky.psi_e, "L": sky.lens_potential}[sys.argv[1]]
    m = fn(D.reshape(-1, 3), 4 if sys.argv[1] == "L" else 7, say=say)
    np.save(os.path.join(bz.CACHE, f"patch_{sys.argv[1]}.npy"), m.reshape(H, W))
