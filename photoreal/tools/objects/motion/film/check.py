#!/usr/bin/env python3
"""check.py FILM...: reads each film frame by frame and looks for pops, freezes and repeats, in the left and right half apart.
A pop is a frame whose change from the one before is far above that of its neighbours; a freeze is no change at all."""
import subprocess, sys
import numpy as np
for path in sys.argv[1:]:
    w, h = 480, 200
    q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    say = [f'{path.split("/")[-1]:18} {q[0]}x{q[1]} at {q[2].split("/")[0]}/s, {len(f)} frames']
    pair = path.split('/')[-1][:-4] in ('deer-walk', 'deer-flee', 'takeoff', 'fish', 'bell', 'sea-giant', 'tree', 'meadow')
    for name, part in ([('OLD', f[:, 20:, :w // 2 - 2]), ('NEW', f[:, 20:, w // 2 + 2:])] if pair else [('all', f[:, 20:])]):
        d = np.abs(np.diff(part, axis=0)).mean((1, 2)); m = np.array([np.median(d[max(0, i - 4):i + 5]) for i in range(len(d))])
        r = d / np.maximum(m, 0.05); worst = int(r.argmax()); pops = [i + 1 for i in np.nonzero((r > 2.5) & (d > 0.15))[0]]
        say.append(f'{name}: change {d.mean():.2f} a frame, sharpest {r[worst]:.1f} x its neighbours at frame {worst + 1}, pops {len(pops)} {pops[:6]}, still frames {int((d < 0.004).sum())}')
    print(' | '.join(say))
