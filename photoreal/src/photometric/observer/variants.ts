/**
 * The engine's own shaders with the observer in them. Each variant is the shader the ordinary frame compiles, with a few
 * named lines changed: where a ray is aimed, where a band's light and opacity are read, where a point is placed. So there
 * is one march, one point pass and one scene pass, and the ordinary ones never see a changed character.
 * A line that is no longer found (or is found too often) throws: a silent miss would draw a wrong sky.
 */
import observerWgsl from '../../shaders/photometric/observer.wgsl?raw';
import { G_NODES, G_UNITY } from './state';

/** Words of the node table (march binding 10): per node the band spectra (as `peak`), the light groups' band flux, grain
 * albedo and asymmetry, and the dust infrared table; then the live spectra. */
export const NODE = { peak: 0, lum: 128, optics: 256, ir: 264, words: 264 + 256 } as const;
export const LIVE_WORD = G_NODES * NODE.words;
/** The band spectra again, scaled to the light the diffuse field holds now (SCALE_WGSL): 128 words a node. */
export const NOW_WORD = LIVE_WORD + 128, TABLE_WORDS = NOW_WORD + 128 * G_NODES;

/**
 * The spectra were summed once, over the catalogue as it stood; the share left to the diffuse field changes as stars
 * resolve. Scale every node by (light now) / (light then) at rest, per population. Once a frame, a few thousand words.
 */
export const SCALE_WGSL = /* wgsl */`
@group(0) @binding(0) var<storage, read_write> t: array<u32>;
fn at(i: u32) -> vec3f { return bitcast<vec3f>(vec3u(t[i], t[i + 1u], t[i + 2u])); }
@compute @workgroup_size(8) fn scale(@builtin(global_invocation_id) id: vec3u) {
  if (id.x >= ${10 * G_NODES}u) { return; }
  let p = id.x % 10u; let g = (id.x - p) / 10u;
  let i = 32u * id.y + select(8u + 3u * (p - 2u), 3u * p, p < 2u);
  let then = dot(at(${G_UNITY * NODE.words}u + i), vec3f(1.0));
  let v = bitcast<vec3u>(at(g * ${NODE.words}u + i) * (dot(at(${LIVE_WORD}u + i), vec3f(1.0)) / max(then, 1e-30)));
  let o = ${NOW_WORD}u + 128u * g + i;
  t[o] = v.x; t[o + 1u] = v.y; t[o + 2u] = v.z;
}`;

type Patch = [from: string | RegExp, to: string, times?: number];
export function patch(code: string, patches: readonly Patch[]): string {
  for (const [from, to, times = 1] of patches) {
    const n = typeof from === 'string' ? code.split(from).length - 1 : [...code.matchAll(new RegExp(from.source, `${from.flags.replace('g', '')}g`))].length;
    if (n !== times) throw new Error(`Observer variant: ${n} places instead of ${times} for ${String(from).slice(0, 90)}`);
    code = typeof from === 'string' ? code.split(from).join(to) : code.replace(from, to);
  }
  return code;
}
const uniform = (binding: number) => `@group(0) @binding(${binding}) var<uniform> ob: Observer;\n${observerWgsl}`;

/** The same variant with the traced ray of a spinning hole compiled in. */
export const withSpin = (code: string, spin: boolean) => spin ? patch(code, [['const OB_SPIN: bool = false;', 'const OB_SPIN: bool = true;']]) : code;

/** Binding of the observer block in every variant. */
export const OB_BINDING = 34;

const MARCH = /* wgsl */`
var<private> ob_s: ObSlide;
var<private> ob_fp: f32 = 1.0;        // footprint on the sky against the plain camera's
var<private> ob_dark: bool = false;
var<private> ob_bright: vec3f;        // young stars' spectrum at this slide over the same at rest
var<private> ob_first: vec3f;         // ship ray before the bend (legs)
var<private> ob_ext: vec3f;           // opacities at this slide
// Spectra at this slide, mixed once a ray: two gas, eight populations a system.
var<private> ob_sed: array<vec3f, 40>;
const OB_NODE: u32 = ${NODE.words}u;
const OB_UNITY: u32 = ${G_UNITY * NODE.words}u;
fn ob_at(i: u32) -> vec3f { return bitcast<vec3f>(vec3u(peak[i], peak[i + 1u], peak[i + 2u])); }
fn ob_node(i: u32) -> vec3f {
  let n = ob_s.i * OB_NODE + i;
  return select(mix(ob_at(n), ob_at(n + OB_NODE), ob_s.f), ob_at(n), ob_s.f == 0.0);
}
// A population's or a gas's spectrum at this slide, as much of it as the diffuse field holds now.
fn ob_peak(i: u32) -> vec3f {
  let n = ${NOW_WORD}u + 128u * ob_s.i + i;
  return mix(ob_at(n), ob_at(n + 128u), ob_s.f);
}
fn ob_lum(sys: u32, g: u32, live: vec3f) -> vec3f {
  let i = ${NODE.lum}u + (8u * min(sys, 3u) + g) * 4u;
  return ob_node(i) * (dot(live, vec3f(1.0)) / max(dot(ob_at(OB_UNITY + i), vec3f(1.0)), 1e-30));
}
fn ob_optics(first: u32, live: vec3f) -> vec3f { return live * ob_node(${NODE.optics}u + first) / max(ob_at(OB_UNITY + ${NODE.optics}u + first), vec3f(1e-6)); }
fn ob_ir(row: u32) -> vec3f { return ob_node(${NODE.ir}u + 4u * row); }
// Turn a ship ray (length d_len, so that t keeps meaning view depth) into the star frame and set what the ray carries.
fn ob_turn(d: vec3f, d_len: f32) -> vec3f {
  let l = ob_look(d / d_len);
  // With the way to the hole marched apart, light from in front must stay: there the dark is cut in the march.
  ob_dark = l.g <= 0.0 || (ob.lens.w > 1.5 && l.past <= 0.0);
  ob_s = ob_slide(select(l.g, 1.0, ob_dark));
  // One round footprint for a patch that is long and thin near the ring. A moving frame has one sample a pixel and takes
  // the whole length, or a small bright source flickers as rays hit and miss it; a still one averages many and stays sharper.
  ob_fp = max(sqrt(l.sky), select(0.6, 1.0, u_acc.jit.w >= 1.0) * l.wide);
  let young = 8u + 15u; let inner = 8u + 21u;
  ob_bright = (ob_node(young) + ob_node(inner)) / max(ob_at(OB_UNITY + young) + ob_at(OB_UNITY + inner), vec3f(1e-30));
  ob_first = d;
  ob_ext = ob_kext(ob_s);
  return l.dir * d_len;
}
// The ray's starlight and gas light. Apart, because the light froxel's cells need neither (nor bind what they need).
fn ob_spectra() {
  for (var s = 0u; s < min(u32(clips[0].cfg.z), 4u); s++) {
    ob_sed[10u * s] = ob_peak(32u * s);
    ob_sed[10u * s + 1u] = ob_peak(32u * s + 3u);
    for (var p = 0u; p < 8u; p++) { ob_sed[10u * s + 2u + p] = ob_peak(32u * s + 8u + 3u * p); }
  }
}
const OB_BLACK: f32 = 20.0;          // tau_V of the dark
`;

export function marchVariant(march: string): string {
  const eyeLine = 'let eye = pan + vec3f(dot(obs.inv_cam_r0.xyz, o_v), dot(obs.inv_cam_r1.xyz, o_v), dot(obs.inv_cam_r2.xyz, o_v));';
  const dirLine = 'let dir = vec3f(dot(obs.inv_cam_r0.xyz, d_v), dot(obs.inv_cam_r1.xyz, d_v), dot(obs.inv_cam_r2.xyz, d_v));';
  return patch(march, [
    ['@group(0) @binding(10) var<storage, read> peak: array<u32, 128>;', `@group(0) @binding(10) var<storage, read> peak: array<u32>;\n${uniform(OB_BINDING)}${MARCH}`],
    // Aim: the march, the split kernels and the light froxel.
    ['m_eye = pan + vec3<f32>(dot(obs.inv_cam_r0.xyz, o_v), dot(obs.inv_cam_r1.xyz, o_v), dot(obs.inv_cam_r2.xyz, o_v));',
      'm_dir = ob_turn(m_dir, m_dlen);\n  ob_spectra();\n  m_eye = camera_eye_world_3d(obs) + m_dir * obs.screen_cfg.z;'],
    [dirLine, dirLine.replace('let dir', 'let ship'), 2],
    [eyeLine, 'let dir = ob_turn(ship, d_len);\n  let eye = camera_eye_world_3d(obs) + dir * shift;', 2],
    ['  let g = ks_ray_geom_basic(gid);\n  let jit', '  let g = ks_ray_geom_basic(gid);\n  ob_spectra();\n  let jit'],
    // Footprint: half-resolution pixels times the bundle's spread on the sky.
    ['let fp_rate = 2. * d_len / obs.reserved0.y;', 'let fp_rate = 2. * ob_fp * d_len / obs.reserved0.y;'],
    ['let fp_rate = 2.0 * d_len / obs.reserved0.y;', 'let fp_rate = 2.0 * ob_fp * d_len / obs.reserved0.y;'],
    ['let pix = 2.0 / obs.reserved0.y;', 'let pix = 2.0 * ob_fp / obs.reserved0.y;'],
    ['let pix = 2.0 / focal;', 'let pix = 2.0 * ob_fp / focal;'],
    ['let fp = a * d_len * 2.0 / focal;', 'let fp = a * d_len * 2.0 * ob_fp / focal;'],
    // Light and opacity at the slid wavelength.
    ['fn l_peak(i: u32) -> Light { return bitcast<vec3f>(vec3u(peak[i], peak[i+1u], peak[i+2u])); }', 'fn l_peak(i: u32) -> Light { return ob_sed[10u * (i / 32u) + select(2u + (i % 32u - 8u) / 3u, i % 32u / 3u, i % 32u < 8u)]; }'],
    ['fn spectrum(pop: u32) -> Light { return l_peak(32u*stellar_sys + 8u+3u*pop); }', 'fn spectrum(pop: u32) -> Light { return ob_sed[10u * stellar_sys + 2u + pop]; }'],
    ['fn l_ext() -> Light { return obs.k_ext_flags.xyz; }', 'fn l_ext() -> Light { return ob_ext; }'],
    ['fn l_cluster(tag: u32) -> Light { return cluster_sed[2u * tag].xyz; }', 'fn l_cluster(tag: u32) -> Light { return cluster_sed[2u * tag].xyz * ob_bright; }'],
    ['let fr = vt_tables[0];\n  let alb = vt_tables[1];\n  let gg = vt_tables[2];',
      'let fr = vec4f(ob_ext, vt_tables[0].w);\n  let alb = vec4f(ob_optics(0u, vt_tables[1].xyz), vt_tables[1].w);\n  let gg = vec4f(ob_optics(4u, vt_tables[2].xyz), vt_tables[2].w);'],
    ['let lum = vt_tables[row + 2u * g + 1u];', 'let lum0 = vt_tables[row + 2u * g + 1u];\n    let lum = vec4f(ob_lum(sys, g, lum0.xyz), lum0.w);'],
    [/vt_dust_ir\[(\(?u\.i[^\]]*)\]\.xyz/g, 'ob_ir($1)', 4],
    // Brightness.
    ['emis_scale = obs.flux_cfg.y / (m_dlen', 'emis_scale = ob_s.gain * obs.flux_cfg.y / (m_dlen'],
    ['let emis_scale = obs.flux_cfg.y / (g.d_len', 'let emis_scale = ob_s.gain * obs.flux_cfg.y / (g.d_len'],
    // The dark, and the leg before a far hole's bend.
    ['let steps = m_march(xp, near, 1e20);', 'let steps = ob_march(xp, near);'],
    ['// A shallow group keeps rays at similar disc latitudes together.', `// The march asks for the ray one segment at a time: straight to the bend, then on along the bent line. A hole nearer than
// the near plane has no first segment.
fn ob_march(xp: vec2f, near: f32) -> u32 {
  if (!ob_has_hole()) { return m_march(xp, near, 1e20); }
  var steps = 0u;
  let bend = ob.lens.y / m_dlen - obs.screen_cfg.z;
  let far_dir = m_dir;
  if (ob.lens.w > 1.5 && bend > near) {
    let eye = camera_eye_world_3d(obs);
    m_dir = ob_first;
    m_eye = eye + m_dir * obs.screen_cfg.z;
    let fp = ob_fp;
    ob_fp = 1.0;
    steps = m_march(xp, near, bend);
    ob_fp = fp;
    m_dir = far_dir;
    m_eye = eye + ob_first / m_dlen * ob.lens.y - m_dir * bend;
  }
  if (ob_dark) {
    if (m_tau <= 0.0) { m_start = near; m_finish = near; }
    m_screen(max(near, bend), OB_BLACK);
    return steps;
  }
  return steps + m_march(xp, max(near, bend), 1e20);
}

// A shallow group keeps rays at similar disc latitudes together.`],
    ['  ks_wg_cls[li] = cls;\n', '  if (valid && ob_dark) { cls = max(cls, 1u); }\n  ks_wg_cls[li] = cls;\n'],
    // A tile's rays part near a hole: its centre ray says nothing about where the others' noise may fade.
    ['if (obs.counts_pad.z == 2u || ns > 4u) { sw', 'if (obs.counts_pad.z == 2u || ns > 4u || ob_has_hole()) { sw'],
    [/( {2}let g = ks_ray_geom\(gid\);\n)/g, '$1  if (ob_dark) { m_tau = OB_BLACK; m_start = g.near; m_finish = g.near; ks_write_output(gid, wg_id.x, li, 0u, g); return; }\n', 4],
    // Froxel depth: distance from the eye, for rays that leave in any direction.
    ['let a = dot(sy.view_from_local * vec4f(l, 1.0) - pan, fwd) + shift;\n      lo = min(lo, a);',
      'let a = length(sy.view_from_local * vec4f(l, 1.0) - camera_eye_world_3d(obs));'],
    ['      hi = max(hi, a);\n    }\n', `      hi = max(hi, a);
    }
    let mid = sy.view_from_local * vec4f(0.5 * (sy.aabb_lo.xyz + sy.aabb_hi.xyz), 1.0);
    lo = min(lo, length(mid - camera_eye_world_3d(obs)) - 0.5 * length(sy.view_from_local * vec4f(sy.aabb_hi.xyz - sy.aabb_lo.xyz, 0.0)));
`],
  ]);
}

/** Points: placed by the inverse of the ray's map, coloured by their own spectrum at the slid wavelength, twice with a hole. */
export function cullVariant(cull: string): string {
  return patch(cull, [
    ['@group(0) @binding(9) var<uniform> optics: CameraOpticsUniform;', `@group(0) @binding(9) var<uniform> optics: CameraOpticsUniform;
${uniform(OB_BINDING)}
// band_lut holds one table per colour node here; the plain table is the node at g = 1.
var<private> ob_slot: u32;
var<private> ob_k: vec3f;
var<private> ob_second: bool;
fn ob_keep(at: u32, v: vec4f) { dust_emit[2u * at] = select(v, vec4f(0.0), ob_second); }`],
    ['  let idx = gid.x;\n  if (idx >= obs.counts_pad.x) {\n    return;\n  }', `  let ob_to = gid.x;
  if (ob_to >= obs.counts_pad.x) { return; }
  // With a hole the second half of the slots are the stars' second images.
  let ob_stars = select(obs.counts_pad.x, obs.counts_pad.x / 2u, ob_has_hole());
  let idx = ob_to % ob_stars;
  ob_second = ob_to >= ob_stars;
  ob_slot = u32(ob.nodes.w);
  ob_k = obs.k_ext_flags.xyz;`],
    [/dust_emit\[2u \* idx\] = (.*);/g, 'ob_keep(ob_to, $1);', 5],
    ['tile_bounds[idx]', 'tile_bounds[ob_to]', 10],
    ['proj_prims[idx]', 'proj_prims[ob_to]'],
    ['u32(obs.screen_cfg.w)', 'ob_slot', 5],
    ['eval_band_lut(0u,', 'eval_band_lut(ob_slot * BAND_LUT_TOTAL_VEC4S,'],
    ['  let shift = obs.screen_cfg.z;\n  let w_scr', `  {
    // Where the star is seen: same distance, other direction. Its light comes from its own spectrum at the slid wavelength.
    let v = vec3f(mu_v.xy, mu_v.z - obs.screen_cfg.z);
    let image = ob_image(vec3f(dot(obs.inv_cam_r0.xyz, v), dot(obs.inv_cam_r1.xyz, v), dot(obs.inv_cam_r2.xyz, v)), u32(ob_second));
    if (image.flux <= 0.0) { tile_bounds[ob_to] = vec4u(0u); return; }
    let range = length(v);
    mu_v = range * vec3f(dot(r0, image.dir), dot(r1, image.dir), dot(r2, image.dir)) + vec3f(0.0, 0.0, obs.screen_cfg.z);
    let s = ob_slide(image.g);
    let rest = eval_band_lut(ob_slot * BAND_LUT_TOTAL_VEC4S, log_amp, u_vec, dust_or_neb, false, false);
    var seen = eval_band_lut(s.i * BAND_LUT_TOTAL_VEC4S, log_amp, u_vec, dust_or_neb, false, false);
    if (s.f > 0.0) { seen = mix(seen, eval_band_lut((s.i + 1u) * BAND_LUT_TOTAL_VEC4S, log_amp, u_vec, dust_or_neb, false, false), s.f); }
    emitted *= seen / max(rest, vec3f(1e-30)) * (s.gain * image.flux);
    ob_slot = s.i;
    ob_k = ob_kext(s);
  }
  let shift = obs.screen_cfg.z;
  let w_scr`],
    ['catalogue_flux(scale, sed, obs.k_ext_flags.xyz,', 'catalogue_flux(scale, sed, ob_k,'],
    ['catalogue_flux(scale * exp(tau), sed, obs.k_ext_flags.xyz,', 'catalogue_flux(scale * exp(tau), sed, ob_k,'],
    ['ext_s * ext_s),\n      vec4<f32>(0.0),', 'ext_s * ext_s),\n      vec4<f32>(ob_k, 0.0),'],
  ]);
}

/** A star is dimmed by the dust at its own slid wavelength, which the point pass left in its record. */
export function rasterVariant(raster: string): string {
  return patch(raster, [
    ['var<workgroup> sh_axes: array<vec2f,64>;', 'var<workgroup> sh_axes: array<vec2f,64>;\nvar<workgroup> sh_k: array<vec3f,64>;'],
    ['sh_axes[tid] = pl.a_row2.xy;', 'sh_axes[tid] = pl.a_row2.xy;\n      sh_k[tid] = pl.a_row0.xyz;'],
    ['exp(-k_ext * dv_tau(mu_s.w)', 'exp(-sh_k[k] * dv_tau(mu_s.w)', 2],
  ]);
}
export const brightVariant = (bright: string) => patch(bright, [
  ['exp(-obs.k_ext_flags.xyz * tau * attScale)', 'exp(-pl.a_row0.xyz * tau * attScale)'],
]);

/** The sky behind: looked up along the turned ray, its mean light at the slid wavelength (`ob_far`, one row per node). */
export function sceneVariant(scene: string): string {
  return patch(scene, [
    ['@group(0) @binding(1) var<uniform> u_sky: SkyLensExtraUniform;', `@group(0) @binding(1) var<uniform> u_sky: SkyLensExtraUniform;
${uniform(OB_BINDING)}
@group(0) @binding(${OB_BINDING + 1}) var<uniform> ob_far: array<vec4f, 64>;
var<private> ob_px: ObSlide;
var<private> ob_sky_gain: vec3f = vec3f(1.0);
var<private> ob_edge: f32 = 1.0;
fn ob_pixel(d: vec3f) -> vec3f {
  let l = ob_look(d);
  ob_px = ob_slide(select(l.g, 1.0, l.g <= 0.0));
  ob_sky_gain = select(ob_px.gain * mix(ob_far[ob_px.i].xyz, ob_far[ob_px.i + 1u].xyz, ob_px.f) / max(ob_far[u32(ob.nodes.w)].xyz, vec3f(1e-30)), vec3f(0.0), l.g <= 0.0);
  ob_edge = select(1.0, ob_cover(l), ob.lens.w == 1.0);
  return l.dir;
}`],
    [/fn pixel_to_world_dir\(p_px: vec2<f32>\) -> vec3<f32> \{([\s\S]*?)return normalize\(([\s\S]*?)\);\n\}/, 'fn pixel_to_world_dir(p_px: vec2<f32>) -> vec3<f32> {$1return ob_pixel(normalize($2));\n}'],
    ['let t_fg = clamp(exp(-obs.k_ext_flags.xyz * tau_v)', 'let ob_dir = pixel_to_world_dir(pos);\n  let t_fg = clamp(exp(-ob_kext(ob_px) * tau_v)'],
    ['i_total = i_fg + t_fg * (i_bg + i_cluster_members) * omega;', 'i_total = i_fg + t_fg * (i_bg + i_cluster_members) * ob_sky_gain * omega;'],
    ['    if (u_sky.artefact_cfg.x == 1.0) {', '    i_total *= ob_edge;\n    if (u_sky.artefact_cfg.x == 1.0) {'],
    ['pitch,t_fg)*omega*smoothstep', 'pitch,t_fg)*ob_sky_gain*omega*smoothstep'],
    // The far-galaxy lists are binned on the plain camera's screen: with the observer on, only their mean is drawn.
    ['if (header.w==0. || any(cell<vec2f(0))', 'if (true || any(cell<vec2f(0))'],
  ]);
}

/** The fused compute scene pass: also gives up the neighbours' preselection, which assumes a pinhole bundle of rays. */
export const sceneTilesVariant = (scene: string) => patch(sceneVariant(scene), [
  ['if (dot(residual,residual)<=bound*bound) {', 'if (dot(residual,residual)<=bound*bound || true) {'],
]);
