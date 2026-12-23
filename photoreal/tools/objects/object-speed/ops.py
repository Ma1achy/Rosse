"""Arithmetic in the shader, read off its text: one for each + - * / on a number, three when the line works on vec3, and the usual weights for built-in
functions. A count to compare designs with, good to about 30 %; not a time."""
import re
W = dict(exp=4, log=4, sin=4, cos=4, atan2=12, sqrt=2, exp2=3, log2=3, pow=8, dot=5, cross=9, normalize=9, length=6, mix=3, smoothstep=8, clamp=2, select=1, min=1, max=1, abs=1, floor=1, ceil=1, fract=1, sign=1)
src = open('../../../src/shaders/photometric/volume/object-march.wgsl').read(); src = re.sub(r'//.*', '', src)
FN = {m[1]: m[2] for m in re.finditer(r'\nfn (\w+)\([^{]*\{\n(.*?)\n\}', src, re.S)}
fill = re.sub(r'//.*', '', open('../../../src/shaders/photometric/volume/object-fill.wgsl').read()); FILL = {m[1]: m[2] for m in re.finditer(r'\nfn (\w+)\([^{]*\{\n(.*?)\n\}', fill, re.S)}
def flat(t):
    n = 0
    for l in t.split(';'):
        l = re.sub(r'\[[^\]]*\]', '', l); w = 3 if re.search(r'\bvec3f|\bp\b[^.]|\bd\b[^.]|\.xyz|\.rgb', l) else 1; n += w * len(re.findall(r' [-+*/] ', l)); n += sum(v * len(re.findall(r'\b%s\(' % k, l)) * (3 if w == 3 and k in ('exp', 'min', 'max', 'mix', 'abs', 'clamp') else 1) for k, v in W.items())
        n += sum(flat(FN[k]) for k in re.findall(r'\b(om_\w+)\(', l) if k in FN and k not in ('om_note', 'om_place', 'om_done', 'om_ring'))
    return n
body = lambda f, a, b='\x00': (lambda t: t[t.index(a):t.index(b) if b in t else None])(FN[f])
g = FN['om_layer_gas']; early = g[:g.index('let hz')]; hole = g[g.index('if (G.x > 0.0) {'):g.index('let size =')]; lit = g[g.index('if (C.x > 0.0) {'):g.index('var lt =')]; ring = g[g.index('if (G.y > 0.0) {'):g.index('let lump = clamp(lumps')]
PART = {'layer, place outside the gas': flat(early) + 60, 'layer, place in the gas': flat(g.replace(hole, '').replace(lit, '').replace(ring, '')) + 90, 'layer, lit from the centre, more': flat(lit), 'layer, round a hole, more': flat(hole), 'layer, third eddies, more': flat(ring) + flat(FN['om_ring']), 'bent path, a place': flat(FN['om_path']) - 1, 'bent path, a ray': flat(re.sub(r'om_layer_leg\([^;]*;', '', body('om_layer', 'let r0 = length'))), 'fewer rays, motion, a block': flat(FILL['moved']), 'fewer rays, fill, a pixel': flat(FILL['fill']) + flat(FILL['of_fetch']),
        'bricks, empty place': 55, 'bricks, full place': flat(body('om_bricks', 'om_place();')) + 45, 'sheet, place': flat(FN['om_sheet_knot']) + 50, 'sheet, piece': flat(FN['om_sheet_piece'])}
if __name__ == '__main__':
    for k, v in PART.items(): print('ops %-36s %d' % (k, v))
