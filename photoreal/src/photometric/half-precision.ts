/**
 * 16-bit floats in the march, where the device has shader-f16.
 *
 * The shaders name a working type, Half, for the values that stay near one
 * (dust-field.wgsl). As written it is f32, so every module is valid WGSL on
 * any device. This rewrites that one block to f16 when a module is built;
 * there is a single shader source and no second code path.
 */
export const HALF_FEATURE = 'shader-f16' satisfies GPUFeatureName;

const BLOCK = /\/\/ #half-precision begin\n[\s\S]*?\/\/ #half-precision end\n/g;
const F16 = `alias Half = f16;
alias Half2 = vec2<f16>;
alias Half3 = vec3<f16>;
alias Half4 = vec4<f16>;
`;

/** The module with Half as f16. `code` has its imports resolved and holds the block once. */
export function halfPrecision(code: string): string {
  if (code.match(BLOCK)?.length !== 1) throw new Error('A shader needs exactly one half-precision block');
  // An enable directive must come before every declaration.
  return `enable f16;\n${code.replace(BLOCK, F16)}`;
}

/** The device has the feature, and the page does not ask for 32 bits (?f16=0, to compare the two). */
export function wantsHalf(device: Pick<GPUDevice, 'features'>, search = globalThis.location?.search ?? ''): boolean {
  return device.features.has(HALF_FEATURE) && new URLSearchParams(search).get('f16') !== '0';
}
