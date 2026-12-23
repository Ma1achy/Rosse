"""Standard views for each round: python rounds.py <round> [size]. Four views of the main disc in visible light."""
import sys; from sheets import *
import scenes
if __name__ == '__main__':
    n = int(sys.argv[1]); w = int(sys.argv[2]) if len(sys.argv) > 2 else 800; h = w * 5 // 8
    s = scenes.main(shape=(NR * 2 // 3, 144, 512) if w < 1200 else (NR, NT, NF)); ims = []
    for inc, az, wd in ((8, 20, 520), (52, 20, 520), (87, 20, 520)):
        c = Camera.orbit(20000, inc, az, wd, w=w, h=h); a = s.image(c, EAGLE, passes=1 if w < 1200 else 2)
        ims.append(finish(f'round{n}-{inc}', a, s.points, c, occult=scenes.OCC, text=f'round {n}: {inc} degrees', keep=True, dist=20000))
    c = scenes.over(s, w, h); a = s.image(c, EAGLE, passes=1 if w < 1200 else 2, detail=2); ims.append(finish(f'round{n}-over', a, s.points, c, occult=scenes.OCC, text='over the surface', keep=True))
    save(tile(ims, 2), f'round-{n:02d}.png')
