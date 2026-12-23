"""clip.py <name> <w> <h> [zoom] [fps]: old | new video from clip.js, native pixels (nearest zoom), slowed so motion can be judged."""
import sys, subprocess, numpy as np
name, w, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); z = int(sys.argv[4]) if len(sys.argv) > 4 else 1; fps = sys.argv[5] if len(sys.argv) > 5 else '20'
D = '$LAB/tmp/bakeoff/sparse-rays/'
a, b = [np.fromfile(f'{D}raw/clip-{name}-{s}.rgba', np.uint8).reshape(-1, h, w, 4)[..., :3] for s in ('old', 'new')]
v = np.concatenate([a, np.full((len(a), h, 4, 3), 255, np.uint8), b], 2)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{v.shape[2]}x{h}', '-r', fps, '-i', '-', '-vf', f'scale=iw*{z}:ih*{z}:flags=neighbor,pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', f'{D}images/{name}.mp4'], input=v.tobytes(), check=True)
f = v.astype(np.float32).mean(-1)
for s, x in (('old', f[:, :, :w]), ('new', f[:, :, w + 4:])): print(s, 'frame-to-frame rms', np.round(np.sqrt(((x[1:] - x[:-1]) ** 2).mean((1, 2))), 2).tolist())
