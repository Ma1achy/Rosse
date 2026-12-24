/**
 * For journeys that fly themselves: does a way clear every solid body, and one that does, round the ones in between. Bodies are balls (a world to its
 * highest ground, or to the top of its air) in the axes and unit of the journey. The last kilometres, over real ground, are `Space.sweep`'s.
 */
import { add, dot, len, mul, sub, unit, aside, type V3 } from './vec';

export interface Obstacle { name: string; c: V3; r: number }
export interface Blocked { name: string; /** time or share of the way at the first place not proven free */ t: number; at: V3 }

/** Least distance of a straight piece from a point. */
export function gapPiece(a: V3, b: V3, c: V3): number { const u = sub(b, a), w = sub(c, a), l = dot(u, u), t = l > 0 ? Math.max(0, Math.min(1, dot(w, u) / l)) : 0; return len(sub(w, mul(u, t))); }

/**
 * Is a curved way free from t0 to t1? `bend`: no part of it is accelerated by more than this (for an orbit, G M over the least distance squared).
 * Between two of its points a curve keeps within bend dt^2 / 8 of the straight line, so a piece is either proven free or halved: nothing is sampled.
 * Obstacles that move: give the way in the obstacle's own axes, one call each.
 */
export function blocked(way: (t: number) => V3, t0: number, t1: number, bend: number, obstacles: readonly Obstacle[], margin = 0, budget = 4096): Blocked | undefined {
  let left = budget;
  const look = (a: number, p: V3, b: number, q: V3): Blocked | undefined => {
    const sag = bend * (b - a) * (b - a) / 8;
    let bad: Obstacle | undefined;
    for (const o of obstacles) if (gapPiece(p, q, o.c) - sag <= o.r + margin) { bad = o; break; }
    if (!bad) return undefined;
    const inside = (x: V3) => obstacles.find(o => len(sub(x, o.c)) <= o.r + margin), A = inside(p);
    if (A) return { name: A.name, t: a, at: p };
    // Out of patience: said to be blocked, never said to be free.
    if (left-- <= 0 || b - a < 1e-12 * Math.max(Math.abs(t1), 1)) return { name: bad.name, t: a, at: p };
    const m = (a + b) / 2, x = way(m);
    return look(a, p, m, x) ?? look(m, x, b, q);
  };
  return look(t0, way(t0), t1, way(t1));
}
/** The same for corners joined by straight lines; t counts them. */
export function blockedLine(points: readonly V3[], obstacles: readonly Obstacle[], margin = 0): Blocked | undefined {
  for (let k = 0; k + 1 < points.length; k++) { const b = blocked(t => add(mul(points[k]!, 1 - t), mul(points[k + 1]!, t)), 0, 1, 0, obstacles, margin); if (b) return { ...b, t: k + b.t }; }
  return undefined;
}
/**
 * A straight way mended: where a ball stands in it, along the line that touches the ball (widened by `margin`), round it on the shorter side, and off
 * along the other touching line. Largest obstacle first, at most `rounds` mends; the result has been tested, or it is undefined.
 */
export function mended(from: V3, to: V3, obstacles: readonly Obstacle[], margin: number, rounds = 16): V3[] | undefined {
  const pts: V3[] = [from, to], order = [...obstacles].sort((a, b) => b.r - a.r || (a.name < b.name ? -1 : 1));
  for (let n = 0; n < rounds; n++) {
    const bad = blockedLine(pts, order, margin);
    if (!bad) return pts;
    const k = Math.min(Math.floor(bad.t), pts.length - 2), o = order.find(x => x.name === bad.name)!, a = sub(pts[k]!, o.c), b = sub(pts[k + 1]!, o.c), A = len(a), B = len(b), r = (o.r + margin) * 1.02;
    if (A <= r || B <= r) return undefined;
    // In the plane of the way and the ball's middle: x towards the start, y to the side the way passes on.
    const x = mul(a, 1 / A), s = sub(b, mul(x, dot(b, x))), y = len(s) > 1e-9 * B ? unit(s) : aside(x), end = angle(dot(b, x), dot(b, y));
    const f = angle(r, Math.sqrt(A * A - r * r)), g = end - angle(r, Math.sqrt(B * B - r * r));
    if (g <= f) return undefined;
    // Corners outside the ball whose sides touch it.
    const m = Math.max(1, Math.ceil((g - f) / 0.3)), h = (g - f) / m / 2, R = r / Math.cos(h), round = Array.from({ length: m }, (_, i) => { const q = f + (2 * i + 1) * h; return add(o.c, add(mul(x, R * Math.cos(q)), mul(y, R * Math.sin(q)))); });
    pts.splice(k + 1, 0, ...round);
  }
  return undefined;
}
const angle = (x: number, y: number) => Math.atan2(y, x);

