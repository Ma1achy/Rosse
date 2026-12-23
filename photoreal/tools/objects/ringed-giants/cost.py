"""What one pixel costs, and the full picture beside the cheap one: python3 cost.py OUTDIR [view ...]
Counted per ray sample, shadows and bounce included: cells stepped, balls tested, skins walked, places lit. Operations are estimates per item (OPS), read from the code."""
import sys, numpy as np, iceviews as V
OPS = dict(cell=22, ball=34, walk=8 * 330, light_full=11500, light_cheap=3600, shape_read=25)     # a skin value is some 330 operations: a third of them noise hashes
def line(name, c, cheap):
    lit = OPS['light_cheap' if cheap else 'light_full']; ref = c[0] * OPS['cell'] + c[1] * OPS['ball'] + c[2] * OPS['walk'] + c[3] * lit; reads = c[0] * 1.3 + c[1] * 2; baked = c[0] * OPS['cell'] + c[1] * OPS['ball'] + c[2] * 8 * OPS['shape_read'] + c[3] * 500; return f'{name:18s}{"cheap" if cheap else "full":6s} cells {c[0]:6.1f} balls {c[1]:6.1f} skins {c[2]:5.2f} lit {c[3]:5.2f}  ops {ref:8.0f}  reads {reads:5.0f}  with skins baked to a 32^3 table {baked:7.0f} ops, {reads + c[2] * 8 + c[3] * 8:5.0f} reads'
if __name__ == '__main__':
    out = sys.argv[1]
    for n in sys.argv[2:] or ['h10m', 'h100m', 'planet-from-among']:
        for cheap in (False, True): L, p = V.near(n, out, 800, cheap, '-cheap' if cheap else '-full'); print(line(n, p.ctr.reshape(-1, 4).mean(0), cheap), flush=True)
