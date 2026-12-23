"""Millimetre pictures: python mm.py <scene>. Quick: the grid is not needed, only the flow map."""
import sys; from sheets import *; import scenes, sand
def sheet(s, name, w=800, hi=(20, 18, 9), bm=3.5):
    ims = []
    for inc, t in zip((8, 52, 88), hi):
        c = Camera.orbit(20000, inc, 20, 430, w=w, h=w * 5 // 8); T = sand.view(s, c, beam_au=bm, dist=20000); print(inc, T.max())
        ims.append(label(Image.fromarray((sand.heat(T, t) * 255).astype('u1')), f'1.25 mm, {inc} degrees', f'brightness temperature, 0 to {t} K, {bm} au beam', c, 20000))
    save(tile(ims, 3), name)
if __name__ == '__main__': sheet(scenes.main(shape=(60, 24, 32), octaves=1), 'mm-test.png', w=640)
