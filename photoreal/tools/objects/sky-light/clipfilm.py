"""Frames to film with one slowly turning exposure (a camera on automatic, smoothed over two seconds). python3 clipfilm.py DIR OUT.mp4"""
import sys, glob, subprocess, numpy as np, camera as P, develop as D
f = sorted(glob.glob(sys.argv[1] + '/*.lin')); Y = P.RGB.T @ np.array([.2126, .7152, .0722]); m = np.array([np.exp(np.mean(np.log(np.maximum(P.load(p)[0][::4, ::4] @ Y, 1e-6)))) for p in f]); k = np.exp(-.5 * (np.arange(-24, 25) / 9.)**2); k /= k.sum(); lm = np.convolve(np.pad(np.log(m), 24, 'edge'), k, 'valid'); card = P.rgb(P.light()) @ D.Y / np.pi
night = np.log(card * 6e-7); expo = card * .30 / np.exp(np.maximum(lm, night)) * np.exp(-.10 * (lm.max() - np.maximum(lm, night)))      # evening is let grow a little dark, as film does
h, w = P.load(f[0])[0].shape[:2]; q = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE)
for i, p in enumerate(f): L, T = P.load(p); q.stdin.write((np.clip(P.picture(L, expo=expo[i], fov=66, stars=1 if expo[i] > 200 else 0, trans=T), 0, 1) * 255).astype('u1').tobytes())
q.stdin.close(); q.wait(); print(len(f), 'frames, exposure from', round(expo[0], 2), 'to', round(expo[-1]))
