"""python kinds.py <scene> <name> <width px>: one scene in the views that suit it."""
import sys; from sheets import *; import scenes
VIEWS = dict(young=[(66, 30, 5200), (66, 30, 900), (80, 200, 2000)], heavy=[(25, 0, 460), (62, 60, 460)], broken=[(22, 0, 520), (55, 90, 520)])
if __name__ == '__main__':
    k, name, w = sys.argv[1], sys.argv[2], int(sys.argv[3]); small = w < 1200; s = getattr(scenes, k)(shape=(NR * 2 // 3, 144, 512) if small else (NR, NT, NF)); ims = []
    for n, (inc, az, wd) in enumerate(VIEWS[k]):
        d = max(20000, 5 * wd); c = Camera.orbit(d, inc, az, wd, w=w, h=w * 5 // 8); a = s.image(c, EAGLE, passes=1 if small else 2)
        ims.append(finish(f'{name}-{n}', a, s.points, c, occult=scenes.OCC, text=f'{k}, {inc} degrees', dist=d))
    save(tile(ims, len(ims) if small else 1), f'{name}.png')
