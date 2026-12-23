import { describe, expect, it } from 'vitest';
import cull from '../../src/shaders/photometric/tile-cull-count.wgsl?raw';
import raster from '../../src/shaders/photometric/tile-radiative-raster.wgsl?raw';
import bright from '../../src/shaders/photometric/telescope-bright.wgsl?raw';
import march from '../../src/shaders/photometric/dust-volume-march.wgsl?raw';
import field from '../../src/shaders/photometric/stellar-field.wgsl?raw';
import { VT_SAMPLER_WGSL } from '../../src/photometric/volume/fill';
import { skyAndLensingShaderCode } from '../../src/photometric/sky-and-lensing-shader';
import { brightVariant, cullVariant, marchVariant, patch, rasterVariant, sceneVariant } from '../../src/photometric/observer/variants';

describe('observer variants of the engine shaders', () => {
  it('finds every line it changes', () => {
    expect(marchVariant(`${field}\n${VT_SAMPLER_WGSL}\n${march}`)).toContain('ob_turn(m_dir');
    expect(cullVariant(cull)).toContain('ob_image(');
    expect(rasterVariant(raster)).toContain('sh_k[k]');
    expect(brightVariant(bright)).toContain('pl.a_row0.xyz');
    expect(sceneVariant(skyAndLensingShaderCode())).toContain('ob_pixel(');
  });
  it('refuses a shader whose lines moved', () => {
    expect(() => patch('a b a', [['a', 'c']])).toThrow(/2 places instead of 1/);
    expect(() => patch('a', [['b', 'c']])).toThrow(/0 places/);
  });
});
