struct Case { a: vec4f, b: vec4f, k0: vec4f, k1: vec4f, floor_y: f32, first: u32, count: u32, air: u32 }
@group(0) @binding(1) var<storage, read> cases: array<Case>;
@group(0) @binding(2) var<storage, read_write> results: array<vec4f>;
@compute @workgroup_size(16) fn main(@builtin(global_invocation_id) id: vec3u) { let i = id.x; if (i >= arrayLength(&cases)) { return; } let c = cases[i]; let r = seen(Limb(c.a, c.b), c.floor_y, Air(c.air, c.k0, c.k1), c.first, c.count); results[2u * i] = r.light; results[2u * i + 1u] = vec4f(r.y, r.share, 0.0, 0.0); }
