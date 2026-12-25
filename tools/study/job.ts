/** What lab.mjs draws: the study's own shader text and numbers, and a kernel that sends parallel rays through it as the old programs did. */
import hostSrc from '../../src/shaders/photometric/study/host.wgsl?raw';
import { studyBuild, studySource, type StudyId } from '../../src/photometric/study/index';
import { StudyRows } from '../../src/photometric/study/rows';
import { studyUniform } from '../../src/photometric/study/uniform';
import data from '../../src/photometric/study/debris.json';

const b64 = (a: ArrayBufferView) => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64');
export async function labJob(name: StudyId, floats: number, steps: number) {
  const s = studyBuild(name), K = s.kind === 'debris' ? 17 : 5, W = Math.round(Math.sqrt(floats / K));
  if (steps || s.kind === 'debris') s.steps = steps || 260;
  const uniform = studyUniform(s, []);
  // Each light in the old program's own numbers.
  const level = s.kind === 'debris' ? data[name as keyof typeof data].level.map((x, c) => c < 14 && x > 0 ? x : 1) : Array<number>(K).fill(1);
  const code = `${hostSrc}\n${studySource(s.kind)}
@group(0) @binding(0) var<storage, read_write> shot: array<f32>;
@group(0) @binding(1) var<uniform> at: array<vec4f, 4>;
fn jit(x: u32, y: u32) -> f32 { var h = x * 0x8da6b343u + y * 0xd8163841u + 0xcb1ab31fu + 5u * 0x9E3779B1u; h = (h ^ (h >> 16u)) * 0x7feb352du; h = (h ^ (h >> 15u)) * 0x846ca68bu; return f32((h ^ (h >> 16u)) >> 8u) / 16777216.0; }
@compute @workgroup_size(8, 8) fn shoot(@builtin(global_invocation_id) id: vec3u) {
  let q = vec2u(id.x, id.y + u32(at[0].w)); if (q.x >= ${W}u || q.y >= ${W}u) { return; }
  let u = (2.0 * (f32(q.x) + 0.5) / ${W}.0 - 1.0) * ${s.half}; let v = (1.0 - 2.0 * (f32(q.y) + 0.5) / ${W}.0) * ${s.half};
  let o = vec3f(${s.right}) * u + vec3f(${s.up}) * v; let d = vec3f(${s.view});
  let h2 = study[STUDY_FRAME].y * study[STUDY_FRAME].y - u * u - v * v; if (h2 <= 0.0) { return; }
  st_look(o, d, -sqrt(h2), sqrt(h2), ${2 * s.half / W}, jit(q.x, q.y));
  for (var c = 0u; c < ${K}u; c++) { shot[(q.y * ${W}u + q.x) * ${K}u + c] = st_out[c]; }
}`;
  return { W, K, code, view: [0, 0, 0], names: s.channels.map(c => c.name), scale: level, uniform: { size: 16 * StudyRows.rows, data: b64(uniform) },
    field: { size: [1, 1, 1], texel: 8, data: '' }, list: { size: [1, 1, 1], texel: 16, data: '' } };
}
