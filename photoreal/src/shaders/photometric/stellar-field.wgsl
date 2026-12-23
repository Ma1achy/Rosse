// GAMER eq. 11. Divide by the angular mean of the ridge at this radius.
// The gas kinematics provide the signed shock offset and corotation.
// Each arm has its own strength, width, extent and clumps; where an arm
// fades its ridge returns to the mean, so the disc stays smooth there.
// x: old stars (or dust), y: twirl, z: young stars.
fn arms(xy: vec2f, dust: bool) -> vec3f {
  let r = length(xy);
  let u = min(254.999, r * 64.);
  let i = u32(u);
  let f = fract(u);
  let delta = select(0., mix(clip.arms[i].shock.x, clip.arms[i+1u].shock.x, f), dust);
  let angle = atan2(xy.y, xy.x) - delta;
  let n = clip.disc.x;
  let width = max(clip.disc.z, .06);
  // Old ridge (or dust lane) and the narrower young ridge.
  let aw = select(1.6, 4.2, dust) / width;
  // Young complexes are about as wide in angle as they are long.
  let ay = max(aw * max(1., clip.ridges.x), clip.ridges.z * r);
  let m = max(n, 1.);
  let closed = m * (1.-pow(1.-1./m, aw+1.))/(aw+1.);
  let closed_y = m * (1.-pow(1.-1./m, ay+1.))/(ay+1.);
  let primary = u32(ceil(n));
  let slots = max(primary, min(8u, u32(clip.ridges.y)));
  var ridge = 0.;
  var lane = 0.;
  var twirl = 0.;
  for (var a = 0u; a < slots; a++) {
    let t = mix(clip.arms[i].phase[a/4u][a%4u], clip.arms[i+1u].phase[a/4u][a%4u], f);
    if (a == 0u) { twirl = t; }
    let x = abs(fract((t-angle) * .15915494 + .5) - .5) * 2.;
    let w = mix(clip.arms[i].width[a/4u][a%4u], clip.arms[i+1u].width[a/4u][a%4u], f);
    let e = mix(clip.arms[i].amp[a/4u][a%4u], clip.arms[i+1u].amp[a/4u][a%4u], f);
    let c = select(mix(clip.arms[i].young[a/4u][a%4u], clip.arms[i+1u].young[a/4u][a%4u], f),
      mix(clip.arms[i].dust[a/4u][a%4u], clip.arms[i+1u].dust[a/4u][a%4u], f), dust);
    let g = mix(clip.arms[i].seg[a/4u][a%4u], clip.arms[i+1u].seg[a/4u][a%4u], f);
    let p = pow(max(0., 1.-x), aw / w);
    // Segments, knots and clouds modulate the ridge only, so the interarm
    // floor stays put; dust shares the old profile.
    let py = select(pow(max(0., 1.-x), ay / w), p, dust);
    if (a < primary) {
      let fade = smoothstep(f32(a), f32(a+1u), n);
      let cy = select(closed_y, closed, dust);
      ridge = max(ridge, closed + e*(p*fade*g - closed));
      lane = max(lane, cy + e*(py*fade*c - cy));
    } else {
      // Forks add a ridge where they leave their arm.
      ridge = max(ridge, e*p*g);
      lane = max(lane, e*py*c);
    }
  }
  let mean = mix(clip.arms[i].shock.yzw, clip.arms[i+1u].shock.yzw, f);
  let start = mix(.12, clip.bar.z, clip.shape.x);
  let strength = min(1., n) * clip.disc.y * smoothstep(.7*start, start+.22, r) * select(.90, .46, dust);
  if (dust) {
    return vec3f(mix(1., max(0., lane)/max(mean.z, 1e-6), strength), twirl, 0.);
  }
  return vec3f(mix(1., max(0., ridge)/max(mean.x, 1e-6), strength), twirl,
    mix(1., max(0., lane)/max(mean.y, 1e-6), strength));
}

// m=1 log-density of the outer disc (lopsidedAt in scene/disc-asymmetry.ts):
// zero inside one scale length, phase-coherent and weakly wound, growing
// past the break. Unit mean on every ring.
fn lopsided(xy: vec2f, kappa: f32) -> f32 {
  let l = clip.lop;
  if (l.x == 0. && l.w == 0.) { return 1.; }
  let r = length(xy);
  let t = r / .55;
  let a = min(1.8, kappa * min(1.5, l.x*smoothstep(1., 3., t) + l.w*max(0., r - clip.lop2.y)/.55));
  let phase = l.y + l.z * log(max(1., t));
  let q = a*a/4.;
  return exp(a*cos(atan2(xy.y, xy.x) - phase)) / (1. + q + q*q/4. + q*q*q/36. + q*q*q*q/576.);
}

// The one disc warp (warpHeight in scene/disc-asymmetry.ts).
fn warp_z(xy: vec2f, gas: bool) -> f32 {
  let r = length(xy);
  let w = clip.warp;
  if (clip.shape.z == 0. || r <= w.x) { return 0.; }
  let x = r - w.x;
  let node = clip.shape.w + w.w * max(0., log(r / clip.lop2.z));
  let s = sin(atan2(xy.y, xy.x) - node);
  return clip.shape.z * x*x/(x + w.y) * s * (1. + w.z*s) * select(1., clip.lop2.w, gas);
}

// Smooth lattice noise with independent, repeatable phases for each octave.
fn lattice(q: vec3f) -> f32 {
  let b = vec3u(vec3i(floor(q)));
  let h = b.x + 317u*b.y + 65537u*b.z;
  var lo = h + vec4u(0, 1, 317, 318);
  var hi = lo + 65537u;
  lo = (lo ^ (lo >> vec4u(16))) * 0x7feb352du;
  hi = (hi ^ (hi >> vec4u(16))) * 0x7feb352du;
  lo = (lo ^ (lo >> vec4u(15))) * 0x846ca68bu;
  hi = (hi ^ (hi >> vec4u(15))) * 0x846ca68bu;
  let f = fract(q);
  let w = f*f*(3.-2.*f);
  let v = mix(vec4f(lo), vec4f(hi), w.z) * 2.32830644e-10 - .5;
  let row = mix(v.xz, v.yw, w.x);
  return mix(row.x, row.y, w.y);
}

// Eq. 5 and 6. Regularise the inverse at zero. Filter each octave
// across a voxel, then fade unresolved contrast back to the mean.
fn patterns(p: vec3f, phase: f32, voxel: f32) -> vec2f {
  let a = .48*phase;
  let q = vec3f(mat2x2f(cos(a), -sin(a), sin(a), cos(a))*p.xy, p.z) + clip.shape.y;
  var disc = 0.;
  var young = 0.;
  for (var k = 1.; k <= 7.; k += 1.) {
    let fd = k / 1.15;
    let fs = (20.+3.*k) / 4.;
    let wd = 1.-smoothstep(.25, 1., voxel*fd);
    let ws = 1.-smoothstep(.25, 1., voxel*fs);
    if (wd > 0.) { disc += wd*lattice(q*fd + k*13.)/k; }
    if (ws > 0.) { young += ws*lattice(q*fs - k*23.)/k; }
  }
  // The nonlinear transforms change the mean as high octaves fade.
  // Reciprocal mean of the inverse and mean of the eighth power,
  // sampled over 600k uniform lattice positions at the voxel sizes below.
  // Restore unit mean before blending to preserve population luminosity.
  let oldNorm = array<f32, 11>(.16566,.16458,.16016,.15561,.14963,.14116,.13064,.11854,.10645,.09656,.09);
  let youngNorm = array<f32, 13>(3.007,2.975,2.856,2.603,2.283,1.961,1.675,1.443,1.269,1.148,1.071,1.028,1.008);
  let d = clamp(voxel * 10., 0., 9.999);
  let y = clamp(voxel * 100. - 3., 0., 11.999);
  let inv = mix(oldNorm[u32(d)], oldNorm[u32(d)+1u], fract(d)) / sqrt(.0081 + disc*disc);
  let clusters = pow(max(0., 1.+young), 8.) / mix(youngNorm[u32(y)], youngNorm[u32(y)+1u], fract(y));
  return vec2f(mix(1., inv, .38*(1.-smoothstep(.25, 1., voxel))),
    mix(1., clusters, 1.-smoothstep(.04, .15, voxel)));
}

fn spectrum(pop: u32) -> vec3f {
  let i = 8u+3u*pop;
  return bitcast<vec3f>(vec3u(peak[i], peak[i+1u], peak[i+2u]));
}

// Unit integral over height. Average across the voxel for thin layers.
fn sheet(z: f32, h: f32, dz: f32) -> f32 {
  return .5*(tanh(clamp((z+.5*dz)/h,-10.,10.))-tanh(clamp((z-.5*dz)/h,-10.,10.)))/dz;
}

fn stellar_density(p: vec3f, voxel: f32, dz: f32) -> vec3f {
  if (clip.spheroid.w > 0.) { return vec3f(0); }
  let r = length(p.xy);
  let bar = clip.bar;
  let bulge = clip.bulge;
  let x = dot(p.xy, bar.xy);
  let y = dot(p.xy, vec2f(-bar.y, bar.x));
  let h = max(.01, clip.disc.w);
  let warp = warp_z(p.xy, false);
  let z = p.z - warp;
  let rd = .55;
  let thick = .423;
  let lop = lopsided(p.xy, 1.);
  var j = spectrum(4u) * (lop*exp(-r/thick)*sheet(z,2.15*h,dz)/(6.283185*thick*thick));
  if (abs(z) < 6.*h+dz) {
    let arm = arms(p.xy, false);
    let phi = patterns(p, arm.y, voxel);
    let surface = exp(-r/rd)*phi.x/(6.283185*rd*rd);
    // Under exp(-r/rd) the radial mean of exp(-r/rd) is 1/4.
    // Each overlapping basis therefore integrates to one independently.
    let inner = exp(-r/rd);
    let outer = (1.-inner)/.75;
    let field = spectrum(3u)*outer + spectrum(6u)*(4.*inner);
    let young = spectrum(5u)*outer + spectrum(7u)*(4.*inner);
    // Young stars carry more of the m=1 and sit on the gas midplane.
    let zy = p.z - warp_z(p.xy, true);
    j += surface * (field*(arm.x*lop)*sheet(z,.68*h,dz)
      + young*phi.y*(arm.z*lopsided(p.xy, clip.lop2.x))*sheet(zy,.25*h,dz));
  }

  // Boxy exponential with the measured geometric mean in-plane scale.
  // Displace the two vertical profiles symmetrically to conserve column.
  let s = max(.015, bulge.x / 1.678);
  let elong = mix(1., 1.26, bulge.w);
  let v = vec2f(x/elong,y*elong)/s;
  let box = mix(length(v), sqrt(length(v*v)), bulge.w);
  // bulge.y is Wegg & Gerhard's exponential z0 over the in-plane scale.
  // sech^2(z/h) tails as exp(-2|z|/h), so the sheet needs h = 2 z0.
  let height = max(.005, 2.*s * bulge.y * (1.-.25*bulge.w));
  // In integrated light a B/P bulge is a peanut: the bar thickens toward
  // its ends, so isophotes dent gently on the minor axis while each column
  // stays centrally peaked. The flare follows the elongated box
  // isodensities, not a slab in x, so no sightline stays unflared.
  // The X itself shows only in unsharp masks
  // (Bureau et al. 2006; Ness & Lang 2016), so no light leaves the axis.
  let split = bulge.w * 1.85*s * tanh(min(10.,dot(v,v))) * exp(-.012*box*box);
  let vertical = sheet(p.z, height + .5*split, dz);
  let peanut = exp(-box)*vertical/(mix(6.283185,7.4163,bulge.w)*s*s);
  let re = max(.025,bulge.x);
  let flat = max(.2,bulge.y);
  let rb = max(.35*voxel,length(vec3f(p.xy,p.z/flat))) / re;
  let fit = clip.spheroid.xyz;
  let spheroid = fit.z * exp(-fit.x*pow(rb,1./bulge.z)-fit.y*log(rb)) / (flat*re*re*re);
  j += spectrum(0u)*mix(spheroid,peanut,bulge.w);
  let major = max(.04,bar.z);
  let minor = max(.025,bar.w);
  // Low-mass discs can carry an off-centre bar; ends differ in brightness.
  let bxy = p.xy - clip.bar2.xy;
  let bx = dot(bxy, bar.xy);
  let u = abs(bx)/major;
  let hz = mix(.72,.4,bulge.w)*h;
  let lobe = .25*major*bulge.w*tanh(min(10.,dot(p.xy,p.xy)/(s*s)))*exp(-4.*u*u);
  let wings = sheet(p.z, hz + .5*lobe, dz);
  let ends = 1. + clip.bar2.z*(bx/major)*smoothstep(.62, .9, u);
  j += spectrum(2u) * (ends*max(0.,1.-u*u)*exp(-abs(dot(bxy, vec2f(-bar.y, bar.x)))/minor)*wings/ (2.666667*major*minor));
  let halo = clip.halo;
  let fit_h = clip.halo_fit;
  let rh = max(.35*voxel, length(vec3f(p.xy, p.z/halo.y))) / halo.x;
  let density = fit_h.z * exp(-fit_h.x*pow(rh,1./halo.z)-fit_h.y*log(rh));
  return j + spectrum(1u)*density/(halo.y*halo.x*halo.x*halo.x);
}
