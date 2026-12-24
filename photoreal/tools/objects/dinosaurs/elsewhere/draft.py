"""draft.py: six bodies for imagined worlds as builder records, each drawn from one seed of ../creature-generator and one bold idea. Writes NAME.body here.
Parts are functions that take sizes and give record lines, so a leg, a head or a tail can be lent from one design to another. All lengths in metres."""
import math, os
H = os.path.dirname(os.path.abspath(__file__))
f = lambda v: f'{v:.4g}'
def cuts(rows): return ''.join('  ' + ' '.join(r if isinstance(r, str) else f(r) for r in q) + '\n' for q in rows)
def spine(z, n, length, dirs, loin, pitch=182): return f'bone root - from=0,0,{f(z)} len={f(length*.01)} dir=0\nchain trunk root n={n} len={f(length)} dir={dirs} from=0,0,0 range=-4,4,-6,6,-3,3\nchain loin root n=2 len={f(loin)} dir={pitch} from=0,0,0 range=-3,3,-3,3,-2,2\n'
def barrel(n, up, dn, w, loin, tail, k, front=None, sq=(1.9, 2.1)):
    """Trunk as a loft: greatest height over and under the spine and half width; shares along it as in the large dinosaurs."""
    P = [(.98, .74, .52, .50), (.80, .86, .74, .70), (.62, .95, .92, .88), (.42, 1, 1, 1), (.22, 1, .98, .98), (.05, .98, .86, .86)]
    o = f'loft bulk k={f(k)}\n'; rows = list(front or [])
    for u, a, b, c in P: x = u * n; i = min(int(x), n - 1); rows.append((f'trunk{i+1}', x - i, up * a, dn * b, w * c, *sq))
    rows += [('loin1', .5, up * loin[0], dn * loin[1], w * loin[2]), ('loin2', .7, up * loin[0] * .86, dn * loin[1] * .76, w * loin[2] * .74)] + tail
    return o + cuts(rows)
def tail(name, n, length, dirs, r, extra='', parent='loin2', lo=.10):
    pair = name.endswith('~'); b = name.rstrip('~'); q = [(f'{b}{max(1, round(u*n+.3))}', .5, r[0] * k, r[1] * k, r[2] * k) for u, k in ((.07, 1.22), (.17, .98), (.30, .74), (.45, .54), (.62, .37), (.80, .23), (.93, .13))]; q.append((f'{b}{n}', .96, r[0] * .05, r[1] * .05, r[2] * .05))
    return f'chain {name} {parent} n={n} len={f(length)} dir={dirs} range=-9,9,-10,10,-4,4 {extra}\n', q
def leg(n, root, at, L, dirs, girth, toes=3, hoof=0, splay=4, fat=1., out=0.):
    """A pillar or a running leg of three long bones and a sole. L: thigh, shank, foot; girth: half width of the shank bone and all else after it."""
    a, b, c = L; g = girth; s = f'''bone {n}a~ {root} from={at} len={f(a)} dir={dirs[0]} splay={splay} r={f(g*1.5)},{f(g*1.08)},{f(g*1.25)} front=1,0,0 k={f(g*.7)} range=-60,60,-14,24,-10,10
bone {n}b~ {n}a~ len={f(b)} dir={dirs[1]} splay={-splay} r={f(g*1.25)},{f(g*.86)},{f(g*.90)} front=1,0,0 k={f(g*.5)} range=-75,75,-3,3,-4,4
bone {n}c~ {n}b~ len={f(c)} dir={dirs[2]} splay={out} r={f(g*.92)},{f(g*.84)},{f(g*1.12)} front=1,0,0 k={f(g*.45)} range=-60,60,-3,3,-4,4
bone {n}d~ {n}c~ len={f(g*2.4)} dir=-9 splay={out} r={f(g*.95)},{f(g*.85)},{f(g*.72)} front=.2,0,1 k={f(g*.35)} range=-60,50
mark foot-{n}~ {n}d~ .5 {f(-g*1.02)} 0
ball {n}pad~ {n}d .15 {f(-g*.55)} 0 r={f(g*1.7)},{f(g*.62)},{f(g*1.35)} k={f(g*.35)}
muscle {n}m1~ {root} {at.split(',')[0]} {f(a*.02)} {f(float(at.split(',')[2])*1.02)} : {n}a .42 {f(g*.7)} {f(g*.5)} : {n}b .07 {f(g*.8)} 0  w={f(a*.30*fat)},{f(a*.25*fat)},{f(g*1.0)} t={f(a*.13*fat)} k={f(g)}
muscle {n}m2~ {root} {at.split(',')[0]} {f(-a*.12)} {f(float(at.split(',')[2])*.86)} : {n}a .48 {f(-g*1.2)} {f(g*.3)} : {n}b .18 {f(-g*.7)} 0  w={f(a*.20*fat)},{f(a*.22*fat)},{f(g*.9)} t={f(a*.11*fat)} k={f(g)}
muscle {n}m3~ {n}a .90 {f(-g*.6)} {f(g*.1)} : {n}b .30 {f(-g*1.0)} {f(g*.1)} : {n}c .04 {f(-g*.6)} 0  w={f(g*1.2)},{f(g*1.6)},{f(g*.7)} t={f(g*1.35)} tend=0,.35 k={f(g*.6)}
ball {n}knee~ {n}b .02 {f(g*.4)} 0 r={f(g*1.15)},{f(g*1.35)},{f(g*1.1)} k={f(g*.6)}
'''
    A = {2: (-14, 14), 3: (-24, 0, 24), 4: (-34, -11, 11, 34)}[toes]
    for i, x in enumerate(A):
        long = (3.4 if not hoof else 1.5) * g * (1.12 if x == 0 or toes == 2 else .95); m = 1.0 if hoof else .92
        s += f'chain {n}toe{i}~ {n}d~ n=2 len={f(long)} from=.35,0,{f(math.sin(math.radians(x))*g*1.35)} dir=-7,-5 splay={x+out} r={f(g*.60)},{f(g*.52)},{f(g*.40)} k={f(g*.25)} range=-20,40\n'
        s += (f'hoof {n}h{i}~ {n}toe{i}2~ .8 0 0 len={f(g*1.35)} wide={f(g*.56)} high={f(g*.85)} slope=52 turn={x}\n' if hoof else f'claw {n}k{i}~ {n}toe{i}2~ .82 {f(g*.05)} 0 len={f(g*1.35)} r={f(g*.34)} dir=2 curve=-30 flat=.75\n')
    return s
def arm(n, root, at, L, dirs, g, finger):
    """Upper arm, forearm, palm, three fingers and a thumb that meets them. g: half width at the elbow."""
    a, b = L; x, y, z = (float(v) for v in at.split(',')); s = f'''bone {n}a~ {root} from={at} len={f(a)} dir={dirs[0]} splay=16 r={f(g)},{f(g*.72)},{f(g*.78)} front=1,0,0 k={f(g*.45)} range=-80,120,-40,80,-60,60
bone {n}b~ {n}a~ len={f(b)} dir={dirs[1]} splay=-12 r={f(g*.78)},{f(g*.56)},{f(g*.54)} front=1,0,0 k={f(g*.36)} range=-60,130,-20,20,-80,80
bone {n}p~ {n}b~ len={f(finger*.52)} dir={dirs[1]-6} splay=-10 r={f(finger*.10)},{f(finger*.13)},{f(finger*.14)} front=1,0,0 k={f(finger*.06)} range=-60,60,-30,30,-20,20
chain {n}t~ {n}p~ n=2 len={f(finger*.62)} from=.30,{f(-finger*.04)},{f(-finger*.19)} dir={dirs[1]-40},{dirs[1]-48} splay=-46 r={f(finger*.09)},{f(finger*.08)},{f(finger*.06)} k={f(finger*.035)} range=-60,60,-60,60
mark hand-{n}~ {n}p~ 1 0 0
muscle {n}m1~ {root} {f(max(0, x-.35))} {f(y*.6)} {f(z*1.2)} : {n}a .35 {f(-g*.18)} {f(g*.25)} : {n}b .08 0 0 w={f(g*2.3)},{f(g*1.8)},{f(g*.7)} t={f(g*1.15)} k={f(g*.9)}
muscle {n}m2~ {n}a .9 0 {f(g*.2)} : {n}b .32 0 {f(g*.25)} : {n}p .05 0 0 w={f(g*.9)},{f(g*1.15)},{f(g*.5)} t={f(g*.95)} tend=0,.35 k={f(g*.5)}
'''
    for i, (o, sp, k) in enumerate(((-.145, -16, .88), (.04, 2, 1.), (.19, 22, .86))): s += f'chain {n}f{i}~ {n}p~ n=3 len={f(finger*k)} from=.96,0,{f(finger*o)} dir={dirs[1]-8},{dirs[1]-24},{dirs[1]-40} splay={sp-10} r={f(finger*.088)},{f(finger*.078)},{f(finger*.060)} k={f(finger*.035)} range=-60,60\nclaw {n}k{i}~ {n}f{i}3~ .88 .002 0 len={f(finger*.15)} r={f(finger*.046)} dir=0 curve=-30 flat=.9\n'
    return s
def neck(n, length, dirs, r0, r1, base, parent, k):
    s = f'chain neck {parent} n={n} len={f(length)} dir={dirs} range=-16,16,-18,18,-9,9\nloft neckflesh k={f(k)}\n'; rows = list(base)
    for u in (.12, .3, .5, .7, .86, .985): x = u * n; i = min(int(x), n - 1); t = u ** .8; rows.append((f'neck{i+1}', x - i, *(a + (b - a) * t for a, b in zip(r0, r1))))
    return s + cuts(rows)
def head(L, pitch, P, J, eye, neck_last, lip, jaw=(.10, -.10), nostril=(.86, .05, .06, .02)):
    """P: outline of the skull (t top bottom halfwidth, in head lengths); J: of the lower jaw; eye: t f o r yaw."""
    s = f'bone head {neck_last} len={f(L)} dir={pitch} range=-60,50,-45,45,-30,30\nbone jaw head from={jaw[0]},{f(jaw[1]*L)},0 len={f(L*(.98-jaw[0]))} dir={pitch+1} range=-40,1,-2,2,-1,1\n'
    s += f'loft skull kind=bone k={f(.028*L)} by=edges\n' + cuts([('head', t, a * L, b * L, w * L, 2.2, 2.3) for t, a, b, w in P]) + f'loft mandible kind=bone k={f(.012*L)} by=edges\n' + cuts([('jaw', t, a * L, b * L, w * L, 2.2, 2.2) for t, a, b, w in J])
    t, ff, o, r, y = eye; s += f'eye eye~ head {t} {f(ff*L)} {f(o*L)} r={f(r*L)} yaw={y} pitch=4 tilt=0 open=1.05 h=.54,.50 lid={f(.10*r*L)}\nknob brow~ head {t+.02} {f((ff+r*1.35)*L)} {f(o*.98*L)} r={f(.07*L)},{f(.018*L)},{f(.022*L)} k={f(.02*L)}\n'
    t, ff, o, r = nostril; s += f'cut nostril~ k={f(.004*L)}\n' + cuts([('head', t, r * L, r * L, r * L, f'f={f(ff*L)}', f'o={f(o*.6*L)}'), ('head', t, r * L, r * L, r * 1.1 * L, f'f={f(ff*L)}', f'o={f(o*1.4*L)}')])
    s += 'groove lipline~ ' + ' : '.join(f'head {t} {f(a*L)} {f(w*L)}' for t, a, w in lip) + f'  w={f(.016*L)} t={f(.024*L)} roll=90 tend=0,.1 k={f(.005*L)}\n'
    return s + f'fine face~ head .5 0 {f(.1*L)} r={f(.62*L)} edge={f(.016*L)}\nfine eyes~ head {eye[0]} {f(eye[1]*L)} {f(eye[2]*L)} r={f(eye[3]*2*L)} edge={f(.0058*L)}\n'
def hide(e, k=1): return f'skin * thick={f(e*.18)} gap={f(e*.6)} slide=.6 edge={f(e)}\nskin trunk*,loin* thick={f(e*.22)} gap={f(e*1.6)} slide=.85 edge={f(e*1.2)}\nskin neck* thick={f(e*.18)} gap={f(e)} slide=.8 edge={f(e*.8)}\nskin head,jaw thick={f(e*.07)} gap={f(e*.16)} slide=.15 edge={f(e*.42*k)}\nskin *toe* thick={f(e*.1)} gap={f(e*.12)} slide=.3 edge={f(e*.42)}\n'
BEAK = ([(-.04, .13, -.14, .13), (.10, .17, -.17, .17), (.24, .175, -.175, .165), (.40, .145, -.165, .125), (.56, .10, -.155, .092), (.74, .045, -.150, .070), (.90, -.03, -.150, .048), (1., -.10, -.150, .022)], [(-.06, .04, -.05, .10), (.15, .02, -.10, .14), (.45, 0, -.09, .095), (.75, -.02, -.07, .062), (.98, -.045, -.06, .024)], [(1.0, -.142, .006), (.88, -.146, .045), (.70, -.148, .070), (.50, -.156, .098), (.32, -.158, .140)])
SHOVEL = ([(-.04, .15, -.17, .17), (.10, .20, -.20, .215), (.26, .20, -.205, .225), (.42, .165, -.20, .19), (.58, .115, -.19, .165), (.74, .07, -.18, .185), (.88, .015, -.175, .225), (.97, -.05, -.17, .215), (1., -.10, -.165, .15)], [(-.06, .04, -.05, .12), (.15, .02, -.12, .19), (.45, 0, -.10, .145), (.74, 0, -.07, .165), (.93, -.005, -.055, .20), (1.01, -.015, -.045, .14)], [(1.01, -.170, .01), (.96, -.174, .20), (.84, -.178, .195), (.68, -.184, .160), (.50, -.192, .165), (.34, -.194, .20)])
SNOUT = ([(-.04, .13, -.18, .15), (.08, .18, -.22, .21), (.20, .20, -.22, .235), (.34, .20, -.21, .19), (.50, .175, -.20, .125), (.68, .145, -.19, .105), (.84, .105, -.185, .092), (.95, .03, -.175, .066), (1., -.04, -.165, .038)], [(-.06, .04, -.06, .13), (.14, .02, -.15, .20), (.40, 0, -.14, .13), (.70, -.005, -.12, .095), (.94, -.01, -.11, .066), (1., -.02, -.08, .035)], [(1.01, -.172, .006), (.94, -.178, .064), (.74, -.188, .094), (.52, -.198, .118), (.34, -.202, .180), (.22, -.19, .218)])
def write(name, why, cell, *parts): open(f'{H}/{name}.body', 'w').write(f'# {why}\nbody {name} cell={f(cell)}\n' + ''.join(parts)); print(name)

# 1. spanneck: six limbs, the neck is a bridge. Seed 3 of world w34 (pull 5.6): a long-necked giant. The first pair of limbs stands under the middle of the neck, so eleven metres of neck lie level over water and bog as over a pier.
t, q = tail('tail', 12, 5.0, '190,200,196,184,174', (.42, .50, .38))
nk = f'''chain neck trunk6 n=14 len=11.0 dir=14,16,10,4,-2,-8,-12,-8,2,10 range=-12,12,-12,12,-6,6
loft neckflesh k=.12
''' + cuts([('trunk6', .5, .72, 1.05, .74), ('neck1', .5, .62, 1.02, .68), ('neck3', .5, .54, .88, .56), ('neck5', .5, .56, .90, .62), ('neck6', .5, .60, .92, .74), ('neck7', .5, .58, .88, .72), ('neck8', .5, .40, .56, .44), ('neck10', .5, .28, .34, .27), ('neck12', .5, .22, .26, .21), ('neck14', .6, .18, .21, .175)])
write('spanneck', 'Spanneck. INVENTED. Home: pull 5.6 m/s2, air 1.37 kg/m3, 17 C, wet, trees to 48 m (world w34 of ../creature-generator, seed 3). Bold idea: a neck carried like a bridge on its own pair of legs.', .036,
  spine(5.05, 6, 3.6, '4,0,-2,2', .8, 184), t, barrel(6, .72, 1.42, 1.02, (.95, .62, .66), q, .24, [('neck1', .6, .56, .80, .58)]), nk,
  head(1.15, -26, *BEAK[:2], (.30, .06, .150, .040, 78), 'neck14', BEAK[2]),
  leg('hind', 'root', '0,-.15,.62', (2.05, 1.75, .95), (-76, -100, -76), .165, 3, 1, 3, .95), leg('mid', 'trunk6', '.0,-.78,.66', (1.85, 1.80, .80), (-104, -82, -84), .150, 3, 1, 3, .85), leg('pier', 'neck6', '.7,-.48,.56', (1.75, 1.95, .85), (-98, -84, -84), .130, 2, 1, 5, 1.0), hide(.105))
# 2. twintail: a hunter on two legs with two tails. Seed 17 of w34. In weak pull a runner's feet grip little: it turns by throwing two tails apart, not by its feet.
t, q = tail('whip~', 11, 3.9, '176,166,160,166,180', (.165, .18, .125), 'splay=20,44,50,36,14 from=.55,.02,.15')
write('twintail', 'Twintail. INVENTED. Home as spanneck (w34, seed 17). Bold idea: two tails, grown from the third pair of limbs its kin still walk on, thrown apart to turn where feet grip little.', .0105,
  spine(2.62, 5, 1.55, '6,12,14,8', .45, 178), t, barrel(5, .27, .66, .37, (.95, .60, .66), [], .09), 'loft whipflesh~ k=.05\n' + cuts([('loin2', .1, .18, .24, .15, 'o=.12')] + q),
  neck(6, 1.15, '40,60,48,24,4', (.25, .34, .22), (.17, .22, .15), [('trunk5', .55, .20, .40, .22)], 'trunk5', .07), head(.92, -8, *SNOUT[:2], (.34, .085, .175, .038, 48), 'neck6', SNOUT[2]),
  leg('hind', 'root', '0,-.12,.21', (1.05, 1.18, .72), (-50, -118, -62), .078, 3, 0, 4, 1.35),
  '''bone arma~ trunk5 from=.35,-.33,.19 len=.40 dir=-118 splay=16 r=.050,.036,.036 front=1,0,0 k=.02 range=-60,60
bone armb~ arma~ len=.38 dir=-34 splay=-8 r=.036,.026,.024 front=1,0,0 k=.015 range=-60,60
chain finga~ armb~ n=3 len=.26 dir=-44,-62 splay=-10 r=.019,.016,.012 k=.008
chain fingb~ armb~ n=3 len=.24 dir=-52,-70 splay=14 r=.018,.015,.011 k=.008
claw ca~ finga3~ .85 0 0 len=.10 r=.014 dir=0 curve=-70 flat=.6
claw cb~ fingb3~ .85 0 0 len=.09 r=.013 dir=0 curve=-70 flat=.6
muscle upper~ trunk5 .0 -.22 .27 : arma .4 -.01 .01 : armb .08 0 0 w=.13,.09,.035 t=.06 k=.05
''', hide(.045))
# 3. kilnback: a heavy grazer of a hot world whose back plates are true radiators. Seed 19 of w30 (34 C, pull 7.0, air 2.5).
t, q = tail('tail', 12, 2.6, '184,190,188,182', (.24, .28, .22)); pl = ''
for i in range(11):
    u = i / 10; b, tt = (('trunk%d' % (6 - int(u * 7.99)), 1 - (u * 7.99) % 1) if u * 7.99 < 6 else ('loin%d' % (int(u * 7.99) - 5), (u * 7.99) % 1)); h = .35 + 1.25 * math.sin(math.pi * (.12 + .80 * u)) ** 1.2; up = .40 + .06 * math.sin(math.pi * u); s = 1 if i % 2 else -1
    pl += f'plate fin{i}~ {b} {f(tt)} {f(up-.06)} .13 len={f(h)} wide={f(.10+.085*h)} t=.030 foot=.90 at=.55 sweep=.16 sharp=.72 wave=.03 dir=90,{15 if i%2 else 21} turn=78\nball finfoot{i}~ {b} {f(tt)} {f(up-.02)} .13 r=.115,.15,.17 k=.10\n'
write('kilnback', 'Kilnback. INVENTED. Home: pull 7.0 m/s2, air 2.5 kg/m3, 34 C with little wind (world w30, seed 19). Bold idea: two rows of upright fins, thin and full of blood, turned face to the wind: at night they shed the heat of the day and shine in the infrared.', .017,
  spine(2.28, 6, 2.3, '4,-4,-10,-12', .55, 182), t, barrel(6, .42, .98, .68, (.95, .68, .66), q, .12), neck(5, .95, '-14,-6,2,-4', (.34, .44, .36), (.24, .30, .25), [('trunk6', .55, .30, .52, .38)], 'trunk6', .08),
  head(.90, -40, *SHOVEL[:2], (.28, .09, .195, .028, 74), 'neck5', SHOVEL[2]), leg('hind', 'root', '0,-.10,.40', (.98, .74, .36), (-72, -106, -64), .088, 3, 1, 5, 1.05), leg('fore', 'trunk6', '.1,-.60,.46', (.78, .62, .28), (-116, -80, -80), .078, 3, 1, 7, .9), pl, hide(.048))
# 4. reedhorn: a herd animal whose crest is a rank of pipes. Seed 12 of w34.
t, q = tail('tail', 12, 2.3, '176,172,172,176', (.17, .20, .15)); pipes = ''
for i, (L, o, p) in enumerate([(1.62, 0, 0), (1.18, .050, 6), (1.02, .092, 13), (.60, .130, 21)]):
    n = f'pipe{i}' + ('~' if o else ''); pipes += f'chain {n} head n=4 len={L} from={f(.22-.075*i)},{f(.105-.20*o)},{o} dir={118+6*i},{134+4*i},{150+2*i},162 splay={p} range=-3,3\nloft {n.replace("pipe","pf")} kind=bone k=.022\n' + cuts([(f'pipe{i}1', -.2, .085, .085, .070), (f'pipe{i}1', .12, .066, .066, .058)] + [(f'pipe{i}{k+1}', .5, r, r, r) for k, r in enumerate((.050 - .004 * i, .038 - .003 * i, .031 - .003 * i, .028 - .003 * i))] + [(f'pipe{i}4', .97, *[.031 - .003 * i] * 3)])
write('reedhorn', 'Reedhorn. INVENTED. Home as spanneck (w34, seed 12). Bold idea: a crest of seven air pipes joined to the nose, each with its own note; a herd sounds chords through forest where nothing is seen beyond thirty metres.', .0095,
  spine(1.98, 6, 1.55, '2,8,12,10', .40, 180), t, barrel(6, .27, .60, .37, (.95, .64, .68), q, .08), neck(6, 1.10, '38,58,60,44,24,8', (.22, .30, .20), (.125, .16, .12), [('trunk6', .55, .19, .36, .22)], 'trunk6', .06),
  head(.72, -20, *BEAK[:2], (.26, .055, .152, .040, 78), 'neck6', BEAK[2]), pipes, leg('hind', 'root', '0,-.10,.22', (.82, .92, .50), (-62, -112, -72), .057, 2, 1, 4, 1.15), leg('fore', 'trunk6', '.2,-.36,.24', (.66, .74, .42), (-112, -80, -84), .050, 2, 1, 4, .8), hide(.036))
# 5. tallwalker: a giant on stilts. Seed 23 of w30's kin line at w34's pull: hollow bones and air sacs, wading through the crowns.
t, q = tail('tail', 9, 3.0, '200,214,212,200,188', (.34, .40, .30))
write('tallwalker', 'Tallwalker. INVENTED. Home as spanneck (w34; outline of seed 23 of w30). Bold idea: height without weight. Air-filled bones and weak pull let a body of nine tonnes stand on legs of nine metres and feed at the top of the wood.', .024,
  spine(9.3, 5, 3.4, '12,18,20,16', .8, 188), t, barrel(5, .52, 1.18, .74, (.95, .62, .66), q, .18), neck(12, 4.7, '40,60,72,76,72,60,40,18', (.40, .52, .36), (.16, .19, .15), [('trunk5', .55, .38, .66, .44)], 'trunk5', .10),
  head(1.10, -18, *BEAK[:2], (.30, .06, .150, .040, 78), 'neck12', BEAK[2]), leg('hind', 'loin1', '.5,-.20,.52', (3.05, 4.05, 1.95), (-80, -99, -82), .176, 3, 0, 9, .62, 4), leg('fore', 'trunk5', '.5,-.72,.56', (3.05, 4.35, 1.75), (-98, -84, -84), .162, 3, 0, 9, .55, 4), hide(.095))
# 6. ossar: the thinking ones. Seed 6 of w34, a maker.
t, q = tail('tail', 12, 1.35, '182,186,188,186,182', (.082, .098, .075))
write('ossar', 'Ossar, the thinking people. INVENTED. Home as spanneck (w34, seed 6), where no great dying came. Level back, long tail as counterweight and seat, two strong arms to carry and hold, two slight ones by the throat for fine work: the middle and the first pair of the six limbs all its kin have.', .0062,
  spine(1.06, 5, .52, '16,26,34,34', .16, 182), t, barrel(5, .088, .225, .135, (.95, .66, .70), q, .035), neck(6, .46, '58,72,74,58,34,12', (.072, .098, .068), (.052, .062, .050), [('trunk5', .6, .066, .125, .082)], 'trunk5', .022),
  head(.30, -12, [(-.05, .22, -.16, .17), (.06, .30, -.19, .22), (.20, .325, -.195, .235), (.34, .28, -.19, .20), (.50, .175, -.18, .145), (.68, .09, -.17, .100), (.86, .02, -.165, .066), (1., -.07, -.155, .026)], *BEAK[1:2], (.36, .10, .185, .070, 58), 'neck6', [(1.0, -.150, .006), (.88, -.158, .058), (.70, -.164, .092), (.50, -.172, .130), (.32, -.176, .180)], nostril=(.86, -.03, .06, .018)),
  leg('hind', 'root', '0,-.04,.078', (.44, .47, .25), (-58, -114, -66), .026, 3, 0, 4, 1.25),
  arm('arm', 'trunk4', '.5,-.13,.085', (.33, .31), (-100, -30), .023, .15), arm('fine', 'trunk5', '.80,-.060,.058', (.21, .22), (-64, -4), .0125, .095), hide(.019))
