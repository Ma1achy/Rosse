// #import ./splat-types.wgsl

// Noise budget (docs/noise-budget.md): the march's error against the noise the
// camera itself will add. Everything is noise power at low spatial frequency,
// flux² per render pixel, so the pixel grid of either side does not matter.
struct NoiseBudget {
  // x: share of the camera's noise power that the march may hold (0: off).
  // y: 1 when film.xyz is the camera's noise, 0 for a detector.
  share: vec4f,
  // Grain as the variance of relative exposure in one render pixel, per layer.
  film: vec4f,
}

// Detector noise power at mean flux `flux` (nMgy per render pixel), as
// expose() in detector.wgsl draws it: photons, sky and dark, read noise and
// quantisation, over the reads of the stack. `seconds`, `stop` and `reads`
// are the meter's (auto_exp_state 0, 1 and 4). A detector pixel of p render
// pixels spreads its variance over p² of them; a finer one averages 1/p².
fn detector_power(flux: vec3f, cam: CameraOpticsUniform, seconds: f32, stop: f32, reads: f32) -> vec3f {
  let metered = cam.exposure.w > 0.5;
  let time = select(1.0, seconds / cam.exposure.y, metered);
  let pupil = select(1.0, cam.exposure.x / stop, metered);
  let dose = pupil * pupil * time;
  let n = max(1.0, select(cam.sampling.w, reads, metered));
  let ideal = cam.opt1.x > 0.5;
  let pitch = select(cam.sampling.x, 1.0, ideal);
  let k = cam.conversion.xyz * select(cam.sampling.y, 1.0, ideal) * dose;
  let charge = max(flux, vec3f(0.0)) * k + cam.background.xyz * dose + cam.band_dark.xyz * (time - dose);
  let stored = cam.band_well.xyz > vec3f(0.0);
  let electronic = cam.band_read.xyz * cam.band_read.xyz + cam.band_gain.xyz * cam.band_gain.xyz / 12.0;
  let variance = select(charge, min(charge, cam.band_well.xyz) + electronic, stored);
  let power = variance * pitch * pitch / (n * max(k * k, vec3f(1e-30)));
  return power * shown_share(flux, power, cam, n);
}

// Displays of the virtual and cinema cameras damp faint detector noise
// (display_exposure), but not the march's error, which they take for signal.
// Count only the noise that stays visible.
fn shown_share(flux: vec3f, power: vec3f, cam: CameraOpticsUniform, reads: f32) -> f32 {
  let total = dot(max(flux, vec3f(0.0)), vec3f(1.0));
  let sn2 = total * total / max(1e-30, dot(power, vec3f(1.0)));
  var gain = 1.0;
  if (cam.exposure.w > 1.5 && cam.exposure.w < 2.5 && cam.opt0.w == 2.0) {
    gain = sn2 / (sn2 + 25.0) * sn2 / (sn2 + 400.0);
  } else if (cam.exposure.w > 0.5 && cam.exposure.w < 1.5 && cam.opt1.x < 0.5 && cam.exposure.z >= 0.0 && reads > 1.0) {
    gain = sn2 / (sn2 + 400.0);
  }
  return gain * gain;
}

// Noise power of the march over the camera's, the worst band. `texel` is the
// error variance of one half-resolution texel, which covers four render
// pixels. The blue-noise jitter puts less than this at low frequency.
fn budget_ratio(texel: vec3f, camera: vec3f) -> f32 {
  let r = 4.0 * texel / max(camera, vec3f(1e-37));
  return max(r.x, max(r.y, r.z));
}
