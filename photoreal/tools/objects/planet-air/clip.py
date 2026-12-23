"""A whole sunset as a clip. python3 clip.py FRAMES WIDTH OUT.mp4 : star from 7 degrees up to 11 below, camera adapting almost fully."""
import os, subprocess, sys, numpy as np, develop as D
from draw import S, BIN, HERE, COAST, CI
if __name__ == '__main__':
    n, w = int(sys.argv[1]), int(sys.argv[2]); d = HERE + '/out/clip'; os.makedirs(d, exist_ok=True); m0 = None
    for i in range(n):
        el = 7 - 18 * i / (n - 1); p = f'{d}/{i:03d}'
        if not os.path.exists(p + '.png'):
            subprocess.run([BIN, 'view', f'air={HERE}/out/earth.air', f'out={p}.lin', f'w={w}', f'h={w * 9 // 16}', 'ss=1', *COAST.split(), f'sheets={CI}', f'sun={el}', 'shafts=0', 'detail=1.5'], check=True, capture_output=True); I = D.load(p + '.lin'); m = D.meter(I[..., :3]); m0 = m0 or 6000.
            dusk = float(np.clip((-el - 4) / 5, 0, 1)); D.save(D.develop(I, fov=65, key=.36 / m * (m / m0)**.07, star=dusk), p + '.png'); os.remove(p + '.lin'); print(i, round(el, 2), f'{m:.3g}', flush=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i', f'{d}/%03d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sys.argv[3]], check=True)
