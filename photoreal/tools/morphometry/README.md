# SDSS morphology comparison

Run in `photoreal/` with npm dependencies already installed. Use a fresh run directory
per build and seed. Keep outputs off the system disk. For this workstation, use the
following environment in both shells.

```sh
export A="$LAB/tmp/asym"
mkdir -p "$A/home"
export HOME="$A/home" CFFIXED_USER_HOME="$A/home" TMPDIR="$A/"
export UV_CACHE_DIR="$A/uv-cache" MPLCONFIGDIR="$A/mpl" XDG_CACHE_HOME="$A/cache"
export PYTHONDONTWRITEBYTECODE=1 UV_NO_ENV_FILE=1
unset PHOTOREAL_BASE
```

In the first shell, install the isolated Python environment and serve the production build.

```sh
uv venv --python 3.12 "$A/env"
uv pip install --python "$A/env/bin/python" statmorph==0.7.3 photutils==3.1.1 astropy scikit-image scipy numpy matplotlib pandas
node_modules/.bin/vite build --configLoader runner --outDir "$A/build"
"$A/env/bin/python" -m http.server 18761 --bind 127.0.0.1 --directory "$A/build"
```

In the second shell, preview the 200 draws per class on CPU. Run the GPU command
again for each batch until the number of JSON completion records equals the plan length.
Each launch releases the lock between batches. The last two arguments are the seed
and the time in seconds after which to stop starting new pairs.

```sh
node tools/morphometry/render.mjs --plan "$A/plan" 200 8926042
zsh "$LAB/tmp/gpulock.sh" perl -e 'alarm shift; exec @ARGV' 420 node tools/morphometry/render.mjs http://127.0.0.1:18761 "$A/stamps" 200 8926042 320
"$A/env/bin/python" -m unittest discover -s tools/morphometry
"$A/env/bin/python" tools/morphometry/compare.py "$A/stamps" --out "$A/smoke" --jobs 2
```

For a comparison, supply an eligible real manifest and a new output directory.

```sh
"$A/env/bin/python" tools/morphometry/compare.py "$A/stamps" --real "$A/reference" --out "$A/comparison" --jobs 2
```

## Inputs and sampling

The renderer alternates preset anchors with rejection sampling from Rosse Surprise.
The anchor list and the thresholds for grouping Surprise draws live in `render.mjs`.
These are generator labels, including proxies for flocculent and lenticular systems.
The proposal draws a target r magnitude in 15.1–18.3 and solves for distance using
intrinsic luminosity, a 0.6 mag attenuation allowance and a minimum angular disc
scale of 1.65 arcsec from the physical potential. The upper redshift is 0.16.
This is a proposal only. Dust, inclination and compact bulges affect measured sizes. Validate overlap and rejection
rates before interpreting any score. Save the build SHA with the run. Never mix
different builds in a resume directory.

The viewer returns planar float32 i,r,g in nanomaggies. The optics tap retains the
PSF and switches off foreground stars, cirrus and the deep field. The calibrated tap
restores those components and includes detector noise. Both use sdss_gri with the
SDSS 2.5 m camera, 54 s, one exposure, native 0.396 arcsec pixels and 256² stamps.
Only the middle r plane enters morphometry. The sky override of 20.1 mag/arcsec²
calibrates the r sky RMS to the v2 pool. Disregard the other bands for photometry.
Headless capture disables the display animation loop to avoid recomputing the
display PSF between native readbacks.

Alternatively supply `manifest.csv` in each input directory. Paths must resolve
inside that directory. Use FITS or NumPy arrays with shape (256,256) or (3,256,256),
or little-endian planar float32 .f32 triplets. Use linear flux, never display RGB.
CSV headers are

* generated — `id,label,observed,clean,fwhm`
* real — `id,label,observed,fwhm,ra,dec`

Use unique IDs, identical label definitions across populations, seeing FWHM in
arcsec and J2000 coordinates in degrees. The real reader vetoes a conservative
one-degree cone around each held-out system before opening any image. Supply
only authorised, unpadded, native cutouts. A prepared manifest is required for
real data. No archive access, Galaxy Zoo label inference or cache conversion is
performed. If only broad labels are defensible, group both manifests accordingly.

## Measurements and limitations

A clipped outer sky estimate beyond 107 pixels is subtracted from observations.
Photutils detects and deblends on a Gaussian-smoothed copy. Statmorph uses the
unsmoothed data and the central label, treating other labels as contaminants.
The clean diagnostic shares that segmentation. Statmorph uses a gain approximation
of 900 electrons per nanomaggy and a Gaussian PSF for Sérsic fitting only.
CAS, Gini, M20, MID, shape, outer and squared RMS asymmetry use statmorph
conventions. Negative noise-corrected RMS squares have no real square root.

Fourier least squares fits sine and cosine modes 1–4 together on deprojected
elliptical annuli around the asymmetry centre. The denominator is the mean intensity.
Annuli span 0.3–1.5 elliptical Petrosian radii. Require b/a ≥ 0.3, 80% azimuthal
coverage and mean signal above three estimated standard errors. Outer averages
require three valid annuli at or beyond 0.8 radii. Pitch RMS uses the unwrapped
m=2 coefficient phase in radians against log radius, with at least five significant
samples. Sparse phase sampling can alias tightly wound arms. Positive mode
amplitudes retain a noise bias. Inspect clean profiles and support counts.

* `stats.csv` retains flags, errors, warnings and radial profiles. Flags ≥2 are
  excluded from observed comparisons. Clean overlays admit an isolated sky
  warning because the PSF wings can be positive throughout a noiseless stamp.
* `classes.csv` maps labels to plot folders. Each contains histograms, three
  scatter planes and paired extremes among eligible generated observations before
  matching. The top-level sheet pools labels. Blank panels mean missing support.
* `pairs.csv` lists one-to-one minimum-cost matches per class. Maximum differences
  are 0.4 aperture magnitudes, 0.2 in ln circular Petrosian radius, 0.3 in ln
  S/N per pixel, 0.25 in ln sky RMS and 0.35 arcsec in seeing. All are measured
  consistently except the supplied seeing. This compares common support only.
* `summary.csv` gives counts, percentiles and Wasserstein distances. Distances
  require five valid values per side. Scale by real IQR, falling back to standard
  deviation. Joint energy uses the same scaling on complete cases for A, shape A,
  C, S, G, M20 and outer A1. The edge-on score omits A1. Its seven-dimensional
  energy is unavailable without sufficient deprojectable galaxies.
* `score.txt` averages normalised distances for those metrics within classes
  then equally across classes. Missing objective terms propagate NaN. A score
  needs real data. Compare retention and tails alongside it. Never accept a rise
  in A alone as evidence of improved structure.

## Survey comparison

For local native v2 FITS use the following from photoreal. Supply a read-only stamp
directory as D and the v1 probe metadata **CSV** as V. Only IDs from D/metadata.csv
are opened, after the one-degree veto. No image directory scan or probe pixels are
needed. The bare float cubes have no band or WCS cards. Verify the middle band,
centering, scale and flux units before using another source.

```sh
"$A/env/bin/python" tools/morphometry/reference.py "$D/metadata.csv" "$V" "$A/ref.csv"
"$A/env/bin/python" tools/morphometry/survey.py "$A/ref.csv" "$A/stamps" "$A/evaluation" --fits "$D" --jobs 4
```

The second command also accepts --real-stats FILE [FILE ...] in place of --fits,
and --generated-stats FILE for cached CSV measurements from the same draws.
Only use trusted local measurement files. The sample records the random pool and
additional stratified observations separately. GZ2 assignments require a unique
counterpart within one arcsecond, no repeated vote ID and agreement within 0.4
model magnitudes. The weighted fractions and decision order are in reference.py.
A smooth vote is compared with the elliptical proxy and non-edge-on featured discs
with the remaining disc subtypes. This is an approximate mapping. The labelled
comparison requires positive spectroscopic redshift below 0.3 and a pair difference
at most 0.025. The random pool has no redshift cut because most targets lack spectra.
Seeing uses the median from the same run/camcol/field where available, otherwise the
nominal camera value. balance.csv distinguishes available proxies from defaults.

Keep only observed centres within five pixels of the target after minimisation.
Read matched.png alongside extremes.png. The former shows observed real and generated
extrema on the matched support, the latter shows generated observed and clean pairs
before matching. KS and two-sample Anderson–Darling statistics are descriptive.
SciPy tables bound AD p-values at 0.001 and 0.25. Nominal p-values do not account
for matching, multiple comparisons or repeated calibration on these objects.

For controlled interventions, retain draw IDs, camera and detector seeds. Use
`paired.py BASELINE/pooled RUN1.csv RUN2.csv --out NEW_DIRECTORY` and repeat for
BASELINE/labelled. Supply a distinct filename stem for each variant. This freezes
the baseline pair assignment and uses only IDs present and eligible across all
supplied runs. Check common vs attempted counts and the unpaired survey comparison.
The summary suppresses statmorph's 100.0 optimisation penalty on failed asymmetry
measurements, even with flag 1. Negative background-corrected values are retained.

### Replaying a disc experiment

An experiment patches procedural parameters onto the original draws. Each
variant keeps the draw IDs, camera, sky and detector noise, so only the patched
parameters change. Pass the JSON as the final argument of
`render.mjs LOCAL_URL DIR 250 8926042 320 EXPERIMENT.json`, with a longer list
of IDs. Use the GPU wrapper above and a fresh output directory.

```json
{
  "ids": ["8926042-barred-1"],
  "variants": {
    "off": { "asymmetry": 0 },
    "strong": { "asymmetry": 2 }
  }
}
```

`asymmetry` scales every seeded departure from symmetry in the shared disc
model (`src/photometric/scene/disc-asymmetry.ts`): 0 is a symmetric galaxy,
1 (the default) draws from the measured population priors, 2 doubles the
drawn amplitudes. Keep the full score and the class breakdown when reviewing
a candidate.

Measure each variant subdirectory separately. Use the original per-class count
and seed so that the requested IDs are available. For one candidate, append
`--figures` to the paired comparison to generate plots and sheets while both
sets of renders are still available. Only use measurement tables with valid
paths to the original real images and generated layers for this step.
