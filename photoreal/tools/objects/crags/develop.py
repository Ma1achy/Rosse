"""Develops linear pictures with photo-real's camera, exposed by the light that falls on open ground (a hand-held light meter), not by the picture's mean:
a frame full of dark forest or water otherwise bleaches the sunlit rock.   develop.py [stops] name ...   out/name.f32 -> out/name.png"""
import sys, os
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here + '/../photo-real')
import camera
def one(path, stops=0.):
    x = camera.load(path); light = camera.load.light; y = camera.develop(x, light=light, gain=.18 / (.18 * float(light @ camera.LUM) / np.pi) * .92 * 2 ** stops)
    return Image.fromarray((np.clip(camera.srgb(y), 0, 1) * 255 + .5).astype(np.uint8))
if __name__ == '__main__':
    a = sys.argv[1:]; s = 0.
    try: s = float(a[0]); a = a[1:]
    except ValueError: pass
    for n in a: one(f'{here}/out/{n}.f32', s).save(f'{here}/out/{n}.png')
