// Runs in the page before the engine: what every pipeline's layout asks of a stage, as WebGPU counts it (by visibility, used or not).
// Read globalThis.__bindings: one row a pipeline. Pipelines with layout 'auto' are listed without numbers.
(() => {
  const D = GPUDevice.prototype, groups = new WeakMap(), layouts = new WeakMap(), rows = globalThis.__bindings = new Map();
  const kind = e => e.texture || e.externalTexture ? 'sampled' : e.storageTexture ? 'storageTexture' : e.sampler ? 'sampler' : e.buffer?.type === 'storage' || e.buffer?.type === 'read-only-storage' ? 'storageBuffer' : 'uniform';
  const wrap = (name, after) => { const real = D[name]; D[name] = function (d) { const out = real.call(this, d); after.call(this, d, out); return out; }; };
  wrap('createBindGroupLayout', (d, out) => groups.set(out, [...d.entries]));
  wrap('createPipelineLayout', (d, out) => layouts.set(out, [...d.bindGroupLayouts].map(g => g ? groups.get(g) ?? [] : [])));
  for (const name of ['createComputePipeline', 'createComputePipelineAsync', 'createRenderPipeline', 'createRenderPipelineAsync']) wrap(name, function (d) {
    const label = `${d.label ?? ''} ${d.compute?.entryPoint ?? d.fragment?.entryPoint ?? ''}`.trim(), all = d.layout === 'auto' ? null : layouts.get(d.layout), stages = {};
    if (all) for (const [name, bit] of [['vertex', 1], ['fragment', 2], ['compute', 4]]) { const c = {}; all.flat().filter(e => e.visibility & bit).forEach(e => { c[kind(e)] = (c[kind(e)] ?? 0) + 1; }); if (Object.keys(c).length) stages[name] = c; }
    rows.set(label + JSON.stringify(stages), { label, auto: d.layout === 'auto', groups: all?.length ?? null, stages, limits: { sampled: this.limits.maxSampledTexturesPerShaderStage, storageBuffer: this.limits.maxStorageBuffersPerShaderStage, storageTexture: this.limits.maxStorageTexturesPerShaderStage, uniform: this.limits.maxUniformBuffersPerShaderStage, sampler: this.limits.maxSamplersPerShaderStage } });
  });
})();
