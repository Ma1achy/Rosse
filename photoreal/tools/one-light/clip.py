"""Frames to a clip: clip.py OUT.mp4 WIDTH EXPOSURE FPS prefix[:label] [prefix2:label2] (side by side)"""
import glob
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from show import FONT, develop, read

out, w, ex, fps = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
sets = [(sorted(glob.glob(f"{p.partition(':')[0]}-[0-9]*.f32")), p.partition(":")[2]) for p in sys.argv[5:]]
h = read(sets[0][0][0], w).shape[0]
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w * len(sets)}x{h}", "-r", fps, "-i", "-",
                       "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
f = ImageFont.truetype(FONT, 16)
for fs in zip(*[s[0] for s in sets]):
    ims = []
    for p, (_, label) in zip(fs, sets):
        im = Image.fromarray((develop(read(p, w), ex).clip(0, 1) * 255 + 0.5).astype(np.uint8))
        if label:
            ImageDraw.Draw(im).text((8, 6), label, font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        ims.append(np.asarray(im))
    ff.stdin.write(np.hstack(ims).tobytes())
ff.stdin.close()
ff.wait()
