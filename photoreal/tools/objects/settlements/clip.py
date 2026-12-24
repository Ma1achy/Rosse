"""python3 clip.py OUT years|dive HOLD: develops raw frames at one exposure; for years, each scene melts into the next over HOLD frames. 24 frames a second."""
import sys, os, glob, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'living-ground')); import develop as D
def one(f):
    im, m = D.load(f); Image.fromarray(D.film(im, m, float(os.environ.get('STOPS', '0')), 0, .2, 0)).save(f[:-4] + '.png'); return f
if __name__ == '__main__':
    out, what, hold = sys.argv[1], sys.argv[2], int(sys.argv[3]); R = sorted(glob.glob(out + ('/[0-9]*.raw' if what == 'years' else '/f*.raw')))
    with ProcessPoolExecutor(4) as p: list(p.map(one, R))
    P = [f[:-4] + '.png' for f in R]; w, h = Image.open(P[0]).size
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{what}.mp4'], stdin=subprocess.PIPE)
    try: font = ImageFont.truetype('DejaVuSerif.ttf', h // 22)
    except OSError: font = ImageFont.load_default()
    for i, f in enumerate(P):
        a = np.asarray(Image.open(f)).astype(np.float32); b = np.asarray(Image.open(P[min(i + 1, len(P) - 1)])).astype(np.float32)
        for k in range(hold):
            t = k / hold; im = Image.fromarray((a * (1 - t) + b * t + .5).astype(np.uint8))
            if what == 'years': y = int(os.path.basename(f)[:4]); y1 = int(os.path.basename(P[min(i + 1, len(P) - 1)])[:4]); ImageDraw.Draw(im).text((h // 30, h // 30), str(round(y + (y1 - y) * t)), font=font, fill=(245, 240, 225), stroke_width=2, stroke_fill=(30, 30, 30))
            ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print(len(P) * hold, 'frames,', len(P) * hold / 24, 's')
