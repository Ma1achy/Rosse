"""The crowd inside a bacterium. crowd.py <out.png> [w h] [rays a pixel]"""
import os, subprocess, sys
import dense, label
sys.path.insert(0, os.path.join(dense.HERE, 'draw')); import look
def main(o, W=1600, H=1100, spp=40, field=130.):
    f = o + '.f'; subprocess.run([os.path.join(dense.HERE, 'draw', 'bin', 'crowd'), f, str(W), str(H), str(field), str(spp), '1'], check=True); a = look.film(look.load(f), .16); os.remove(f)
    label.label(a, field * 1e-9, 'drawn view: no instrument sees this', 'inside a bacterium, as full as it is: ribosomes (tan), enzymes, transfer RNA (gold), DNA (blue). Colours are signs').save(o)
if __name__ == '__main__': main(sys.argv[1], *[int(v) for v in sys.argv[2:5]])
