@group(0) @binding(0) var<storage, read> dirs: array<vec4f>;
@group(0) @binding(1) var<storage, read> obs: Observer;
@group(0) @binding(2) var<storage, read> hol: Hole;
@group(0) @binding(3) var<storage, read> tab: array<vec2f>;
@group(0) @binding(4) var<storage, read> rnd: vec4f;
@group(0) @binding(5) var<storage, read_write> out: array<vec4f>;
@compute @workgroup_size(64) fn flat_main(@builtin(global_invocation_id) i: vec3u) { let n = arrayLength(&dirs); if (i.x >= n) { return; } let s = boost_view(dirs[i.x].xyz, obs); let g = own_g(s.dir, obs); let w = slide(g, 1.0, obs); out[i.x] = vec4f(s.dir, s.g); out[n + i.x] = vec4f(w, g, delay_circle(vec3f(3.0, 1.0, 0.5), vec3f(1.0, 0.0, 0.0), vec3f(0.0, 1.0, 0.0), 0.8, 0.9, dirs[i.x].w, 1.0)); }
@compute @workgroup_size(64) fn hole_main(@builtin(global_invocation_id) i: vec3u) { if (i.x >= arrayLength(&dirs)) { return; } out[i.x] = hole_view(dirs[i.x].xyz, hol); }
@compute @workgroup_size(64) fn round_main(@builtin(global_invocation_id) i: vec3u) { if (i.x >= arrayLength(&dirs)) { return; } out[i.x] = round_view(dirs[i.x].xyz, Round(rnd.xyz, rnd.w), &tab); }
