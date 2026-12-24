"""How things move in a turning world: paths as seen by one who stands there. Same laws as src/holds.rs, worked out again here so that each checks the other. motion_sheet.py OUT.png"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.load_default(size=s)
TAU = 2 * math.pi
def thrown(r, w, h, vx, vh, t):
    rr = r - h; px = (vx + w * rr) * t; py = -rr + vh * t; a = math.atan2(px, -py) - w * t; a -= TAU * round(a / TAU); return a * r, r - math.hypot(px, py)
def rain(r, w, h, vt0, dt=.005):
    k = 9.80665 / vt0 ** 2; p = [0., -(r - h)]; u = [0., 0.]; out = [(0., h)]; n = 0
    while math.hypot(*p) < r and n < 200000:
        s = math.hypot(*u); a = (w * w * p[0] + 2 * w * u[1] - k * s * u[0], w * w * p[1] - 2 * w * u[0] - k * s * u[1]); u = [u[0] + a[0] * dt, u[1] + a[1] * dt]; p = [p[0] + u[0] * dt, p[1] + u[1] * dt]; n += 1
        if n % 40 == 0: out.append((math.atan2(p[0], -p[1]) * r, r - math.hypot(*p)))
    return out
W, H = 2400, 1500
im = Image.new('RGB', (W, H), (246, 243, 236)); d = ImageDraw.Draw(im); ink = (40, 44, 52)
d.text((60, 36), 'How things move in a turning world', fill=ink, font=F(46)); d.text((60, 96), 'offline drawing. Seen by one who stands on the floor; the floor moves to the right. Paths worked out, no air for the balls.', fill=(90, 94, 100), font=F(24))
cols = {'up': (196, 70, 48), 'with': (40, 104, 168), 'against': (206, 146, 30), 'drop': (70, 130, 80)}
def panel(x0, y0, w, h, r, g, name, span, high):
    om = math.sqrt(g / r); s = min(w / span, h / high); cx = x0 + w / 2; base = y0 + h
    def at(u, z): a = u / r; q = r - z; return cx + q * math.sin(a) * s, base - (r - q * math.cos(a)) * s
    d.line([at(span * 1.22 * (i / 60 - .5) - span * .08, 0) for i in range(61)], fill=ink, width=5); d.text((x0, y0 - 74), name, fill=ink, font=F(28)); d.text((x0, y0 - 38), f'radius {r} m, {g / 9.80665:.2f} g, {om * 60 / TAU:.2f} turns a minute', fill=(90, 94, 100), font=F(22))
    c = 15 * math.sqrt(.5)
    for key, vx, vh, h0 in [('up', 0, 10, 1.5), ('with', c, c, 1.5), ('against', -c, c, 1.5), ('drop', 0, 0, 20)]:
        pts = []; t = 0
        while t < 400:
            u, z = thrown(r, om, h0, vx, vh, t)
            if z < 0 or abs(u) > r * 3: break
            pts.append(at(u, z)); t += .02
        if len(pts) > 1: d.line(pts, fill=cols[key], width=4)
        if pts: x, y = pts[-1]; d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=cols[key])
    d.line([at(0, 0), at(0, 1.7)], fill=ink, width=5); x, y = at(0, 1.9); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=ink)
    d.line([(x0, base + 70), (x0 + 10 * s, base + 70)], fill=ink, width=3); d.text((x0 + 10 * s + 10, base + 56), '10 m', fill=ink, font=F(20))
panel(70, 250, 700, 420, 104, 6.6, 'The long way (ship)', 70, 24); panel(850, 250, 700, 420, 862, 9.5, 'Wheel valley', 70, 24); panel(1630, 250, 700, 420, 900, 2.6, 'Rubble bag', 160, 55)
y = 800
for k, t in [('up', 'thrown straight up at 10 m/s'), ('with', 'thrown at 15 m/s, 45 degrees, with the spin'), ('against', 'the same throw against the spin'), ('drop', 'let go 20 m up')]: d.line([(70, y + 12), (120, y + 12)], fill=cols[k], width=6); d.text((134, y - 4), t, fill=ink, font=F(24)); y += 36
# rain: a round section with streaks from cloud height
def world(cx, cy, R, r, g, name, hh, lines):
    om = math.sqrt(g / r); s = R / r; d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=ink, width=5); d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=ink); p = rain(r, om, hh, 6.5)
    for i in range(24):
        a0 = TAU * i / 24; q = [(cx + (r - z) * s * math.sin(a0 + u / r), cy + (r - z) * s * math.cos(a0 + u / r)) for u, z in p]; d.line(q, fill=(60, 110, 170), width=3)
    d.arc([cx - 60, cy - 60, cx + 60, cy + 60], 200, 330, fill=(150, 60, 50), width=5); d.text((cx - 300, cy + R + 14), name, fill=ink, font=F(26)); d.text((cx - 300, cy + R + 48), lines % abs(p[-1][0]), fill=(90, 94, 100), font=F(21))
world(1080, 1090, 270, 1600, 8.0, 'Rain in the paired valleys, from cloud 900 m up', 900, 'it lags %d m behind the floor and leans 6 degrees at the ground')
world(1880, 1090, 270, 104, 6.6, 'Sprinklers in the ship, from 8 m up', 8, 'it lags %.1f m and leans 22 degrees')
y = 980
for l in ['A brook along the axis runs as at home.', 'A brook round the drum needs a bed that falls', 'outward; its water weighs more running with', 'the spin and less against it.', 'A bird that flies against the spin as fast as', 'the floor moves (90 m/s in the wheel, 48 m/s', 'in the bag) weighs nothing. Fliers of the bag', 'climb by turning against the spin.']: d.text((70, y), l, fill=ink, font=F(24)); y += 34
im.save(sys.argv[1])
