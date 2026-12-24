# psf-split: one blur made of two (for the psf-sampling job)

The owner's idea: split the point spread, so the march does its own part of the blur and one cheap blur over the whole scene finishes it, giving the true spread for everything with nothing blurred twice.

Convolutions chain: P = A * B. Test it as version (F), alongside (A) to (E).
- **A, small and smooth:** the marched light gets it from how rays are placed and rebuilt (the rays' own kernel, including the half-resolution step and any 3x3 tent or history kernel, measured as it really is). Stars, clusters and galaxies get the same A exactly, drawn as small A-shaped spots. Dust dims them before any blur.
- **B, shared:** one pass over the finished sum. In Fourier space B = P / A. Gaussians are exact (variances subtract). For Airy, Moffat, spikes and wings, find how wide A can be before B needs negative or large values, and give the error against the width of A for each instrument and band.
- **Views where P is narrower than A** (wide views, under a pixel): B would have to sharpen. Do not amplify noise: shrink A, or limit B and report the remaining blur.
- **Today:** measure whether the half-resolution march and its tent are blurred again by the full P, so that marched light is softer than stars. If so, B would correct that: show the size of the effect, still and moving, per instrument.
- Check colour (P widens with wavelength), blur that varies over the field, seeing, film scatter, noise after B, and reuse of kernels when zoom changes.
- Compare with keeping separate layers, each with its own blur (blurs also add: the blur of a sum is the sum of the blurs), at its extra cost and memory.
