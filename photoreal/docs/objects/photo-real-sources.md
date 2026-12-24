# Literature for a procedural photoreal nature renderer

Labels
- **SEARCH**: taken from a search-engine summary. The paper or page itself was NOT opened.
- **READ**: full text opened. **There are no READ items in this file.** Page fetches were refused by the network rules (tried once each on two more hosts, then stopped).
- **PRIOR**: from the author model's memory, not confirmed by a search. Check before relying on it.
- **CALC**: arithmetic done here from stated inputs.
- "Take" lines are advice/inference, not claims from the source.

---

## Part 1. Sources

### Light and air

**1. Clear-sky sun and sky illuminance** (NIST/NBS daylight notes; thesis; daylight papers)
Links: https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1148.pdf , https://etheses.whiterose.ac.uk/id/eprint/2959/1/DX203027.pdf , https://en.wikipedia.org/wiki/Daylight
- SEARCH: direct sun on a horizontal surface can reach "up to seven times" the sky's illuminance under clear sky (thesis).
- SEARCH: a humid-climate study puts the clear-sky diffuse share at about 20% (so about 4:1).
- SEARCH: average clear-sky direct extinction coefficient 0.210 (IES journal paper on NBS measurements). Luminous efficacy 106 lm/W for direct sun, 116 lm/W for clear sky (scan was garbled).
- SEARCH: direct noon sun up to ~120 klx; shade lit by a full clear sky ~20 klx.
- Not found: a measured table by sun height. CALC table, using extinction 0.210 (SEARCH), solar constant 127.5 klx and the IES clear-sky fit 0.8 + 15.5*sqrt(sin h) klx (both PRIOR), Kasten-Young air mass (PRIOR):

| sun height | sun on horizontal, klx | sky, klx | sun:sky | sky share of total |
|---|---|---|---|---|
| 5 | 1.3 | 5.4 | 0.2 | 81% |
| 10 | 6.9 | 7.3 | 0.9 | 51% |
| 15 | 14.8 | 8.7 | 1.7 | 37% |
| 20 | 23.7 | 9.9 | 2.4 | 29% |
| 30 | 41.9 | 11.8 | 3.6 | 22% |
| 45 | 67.0 | 13.8 | 4.8 | 17% |
| 60 | 86.7 | 15.2 | 5.7 | 15% |
| 75 | 99.1 | 16.0 | 6.2 | 14% |

  It agrees with both SEARCH anchors (about 20% diffuse, never above 7:1). High, clean mountain air should give higher ratios than this.
- Take: test the sky model against this table on a flat white card. Remember that real shadows see only part of the sky, plus bounce light. A surface facing the sun at 15 degrees gets roughly 4x the horizontal value (CALC, 1/sin 15).

**2. Colour of skylight and shade** (Hernandez-Andres group, Granada; colour temperature references)
Links: https://opg.optica.org/abstract.cfm?URI=josaa-18-6-1325 , https://ui.adsabs.harvard.edu/abs/1999ApOpt..38.5703H/abstract , https://digibug.ugr.es/handle/10481/47128 , https://en.wikipedia.org/wiki/Color_temperature
- SEARCH: 2600 daylight spectra over two years; a CCT formula valid from 3000 to 10^6 K covers daylight and skylight. Middle half of simulated total daylight: 5712 to 7757 K.
- SEARCH (non-academic pages): midday sun measured 5760 K; open shade 7000 to 10,000 K; blue sky 12,000 to 18,000 K; clear poleward sky 15,000 to 27,000 K.
- The sources disagree with each other because "shade" (sky + bounce) is not "sky patch".
- Take: do not tint shadows by hand. If the sky and bounces are right, a sunlit-white balance leaves shade around 7000-10,000 K; only shade that sees nothing but north sky should go bluer. Approximate linear sRGB for a 10,000 K shade under a 5700 K white: about 0.8 : 0.95 : 1.25 (PRIOR, rough).

**3. Bruneton 2016, evaluation of 8 clear-sky models**
Link: https://www.arxiv.org/abs/1612.04336
- SEARCH: compares Preetham, Hosek, Bruneton and others with measured sky radiance (Kider et al.) and libRadtran. States that air molecules absorb about 1.5% of visible light, mostly ozone. Per-model error figures were not in the summary.
- PRIOR: Preetham is the weakest near the sun and at low sun. Hosek-Wilkie is better but is ground-level only, has no below-horizon part and gives no aerial perspective. Precomputed/spectral models are closest to the reference.
- Take: with a CPU path tracer, march the real atmosphere (or precompute it) so that sky, sun colour and haze come from one set of coefficients.

**4. Hillaire 2020, scalable sky and atmosphere**
Links: https://diglib.eg.org/handle/10.1111/cgf14050 , https://blog.selfshadow.com/publications/s2020-shading-course/hillaire/s2020_pbs_hillaire_slides.pdf ; scale-height code: https://projects.blender.org/archive/blender-archive/src/commit/00a3c297d254ee7acb375206d7ed0cf6f0ef9ef9/intern/sky/source/sky_nishita.cpp
- SEARCH: ground-to-space atmosphere, cheap approximation for multiple scattering, lookup tables independent of screen resolution. Blender's sky uses scale heights 8 km (Rayleigh) and 1.2 km (Mie), Mie scattering 2e-5 /m, and a tent-shaped ozone layer from 10 to 40 km.
- PRIOR (two targeted searches failed to confirm): Rayleigh scattering RGB 5.802, 13.558, 33.1 x1e-6 /m; Mie scattering 3.996e-6 /m, absorption 4.4e-6 /m, g = 0.8; ozone absorption 0.650, 1.881, 0.085 x1e-6 /m.
- Take: include ozone; without it, high-sun zenith and twilight sky lose their deep blue (PRIOR). Include multiple scattering, or the horizon goes too dark and shadows too blue.

**5. Visibility and extinction in clean mountain air** (US EPA / Forest Service / Canada)
Links: https://www.fs.usda.gov/air/visibilityTerminology.htm , https://www.epa.gov/sites/default/files/2015-05/documents/appc.pdf , https://www.canada.ca/en/environment-climate-change/services/air-pollution/publications/georgia-basin-puget-sound-report-2014/chapter-9.html
- SEARCH: clean-air (Rayleigh only) extinction is ~10 /Mm at 1500-1800 m height. Visual range (km) = 3910 / extinction (/Mm), so ~390 km when pristine. Haze index dv = 10 ln(b/10).
- CALC transmission, broadband green:

| extinction, /Mm | visual range, km | 1 km | 5 km | 10 km | 20 km | 40 km |
|---|---|---|---|---|---|---|
| 10 (pristine) | 391 | .99 | .95 | .90 | .82 | .67 |
| 15 | 261 | .99 | .93 | .86 | .74 | .55 |
| 20 | 196 | .98 | .90 | .82 | .67 | .45 |
| 30 | 130 | .97 | .86 | .74 | .55 | .30 |

- PRIOR: good western-US days are about 12-20 /Mm; ordinary European summer air 40-100+.
- Take: a cliff 2 km away in clean air loses only 2-4% of its contrast. Strong haze at 1-2 km says "humid valley" or "fake". Haze must be wavelength dependent: blue is added to dark distant forest first, while distant snow goes slightly yellow.

### Image statistics

**6. Torralba & Oliva 2003, statistics of natural image categories; Oliva & Torralba 2001**
Links: https://people.eecs.berkeley.edu/%7Eefros/courses/AP06/Papers/torralba-network-03.pdf , https://people.csail.mit.edu/torralba/courses/6.870/papers/IJCV01-Oliva-Torralba.pdf
- SEARCH: power spectrum falls as 1/f^a. Natural scenes, mean (standard deviation) per image: horizontal 1.98 (0.58), oblique 2.02 (0.53), vertical 2.22 (0.55). Natural scenes vary more in spectral shape than man-made ones.
- SEARCH: forests are described as enclosed and vertically structured; mountains stretch toward the horizon. No forest/mountain slope numbers appeared in two searches.
- PRIOR: forest images have the flatter spectra (more fine detail at all places, near-isotropic); open mountain/coast images the steeper ones, with energy concentrated by the horizon.
- Take: measure the slope of each render on linear or gamma-encoded luminance, consistently. Accept about 1.5-2.6. A slope well above 2.6 means too smooth; well below 1.5 means noise or over-dense texture. The large spread makes this only a gross-error test.

**7. Slope range from an aesthetics image toolbox; Ruderman & Bialek "Scaling in the woods"**
Links: https://arxiv.org/pdf/2408.10616 , https://link.aps.org/doi/10.1103/PhysRevLett.73.814
- SEARCH: amplitude slope typically 0.8 to 1.5, peak 1.2 (double it for power). Woodland images: contrast statistics are scale invariant with "nearly exponential tails"; power spectrum has a nontrivial exponent (PRIOR: 1.81, i.e. 2 - 0.19).
- Take: check that the histogram of local log contrast keeps its shape when the render is downsampled 2x, 4x, 8x. CG often fails here: detail exists at one scale (texture) and is missing between texture and object scale.

**8. Local contrast in natural scenes** (Frazor & Geisler 2006; Mante et al. 2005)
Links: https://www.cns.nyu.edu/csh/csh06/PDFs/VR_2006_ContrastStats.pdf , https://pubmed.ncbi.nlm.nih.gov/16286933/
- SEARCH: 300 calibrated rural images; local luminance and local contrast are statistically independent. Natural luminance has strong positive skew.
- PRIOR: typical local RMS contrast (deviation/mean over a small patch) is around 0.2-0.4 in vegetation and much lower in sky.
- Take: shadows must carry as much relative contrast as sunlit parts. Flat, detail-free shadows (one ambient term) break this independence.

### Rock and scree

**9. Bed thickness distributions**
Links: https://zsylvester.github.io/img/bed_thicknesses.pdf , https://eprints.whiterose.ac.uk/id/eprint/130983/ , https://www.searchanddiscovery.com/documents/2011/40794burgess/ndx_burgess.pdf
- SEARCH: turbidites (sandstone/shale) are best fit by lognormal, sometimes several lognormals mixed. Shallow carbonates have been claimed exponential, but of 56 outcrop sections, over half deviate markedly from exponential and 16 fit well.
- Take: use a lognormal *mixture*: a thin population and a thick population. For massive limestone, exponential is an acceptable alternative. Never use equal beds. Spread: sigma of ln(thickness) about 0.6-1.0 (PRIOR).

**10. Dachstein limestone cycles (Alps)**
Links: https://www.kgs.ku.edu/Publications/Bulletins/169/Fischer/index.html , https://ui.adsabs.harvard.edu/abs/1995IJEaS..84..287S/abstract
- SEARCH: about 200 cycles with mean thickness 5-6 m. In one study of 558 beds, 21.7% pinch out sideways and 13.3% change thickness by >10% (mean change 50%). Cycle thickness frequencies are exponential.
- Take: group beds into larger cycles of about 5 m, and let about one bed in five disappear along the cliff. Perfectly continuous stripes are a visible CG fault.

**11. Joint spacing against bed thickness**
Links: https://personal.ems.psu.edu/~jte2/references/link165.pdf , https://faculty.uml.edu/nelson_eby/89.520/Professional%20Papers/Stratigraphic%20Controls%20on%20Fracture%20Spacing.pdf , https://upcommons.upc.edu/server/api/core/bitstreams/81609cf0-bf91-49fd-a038-f44522ef45a9/content
- SEARCH: spacing grows in proportion to bed thickness in limestone and chalk; mudrock behaves differently. One thesis gives spacing/thickness 0.8-1.2 at saturation. A Quebec limestone has much larger ratios.
- PRIOR: wider published range about 0.3-1.2 for well-jointed beds, up to several where poorly jointed.
- Take: cut each bed separately, spacing = thickness x lognormal(median ~1, sigma ~0.4). Thick beds give big blocks, thin beds small ones. Only a few "master joints" run through many beds and shape buttresses and gullies.

**12. Roughness of rock surfaces** (Candela et al. 2012; Hurst exponent studies)
Links: https://www.ipgp.fr/~klinger/web_Yann/papiers/candela_JGR12.pdf , https://ar5iv.labs.arxiv.org/html/2111.08661
- SEARCH: faults are self-affine from 50 mm to 50 km; Hurst exponent about 0.58 +/- 0.07 along slip, larger across it. Lab-broken limestone and sandstone are also self-affine. No number was found for weathered cliff faces.
- PRIOR: fresh fractures about 0.8; many weathered surfaces 0.5-0.8.
- Take: displace joint faces with self-affine noise, H 0.6-0.8 (height deviation over length L grows as L^H). Bedding and joints supply the large forms; noise alone never makes a cliff.

**13. Block sizes in rockfall and talus**
Links: https://boa.unimib.it/retrieve/9bc5af54-6b9b-40da-81de-39f7f93d4e3f/Lanfranconi-2024-Engineering%20Geology-VoR.pdf , https://www.doi.org/10.1007/S10346-015-0600-7 , https://link.springer.com/article/10.1007/s11069-024-06432-4
- SEARCH: fragments follow a power law above a rollover size (one fit good only for blocks >= 0.05 m3). In-place blocks are best fit by a generalised exponential out of 79 tested. Rockfall volume-frequency exponents 0.3-1.0, lower in massive rock. No median size in metres for limestone was found.
- Take: body = lognormal, with a power-law tail of rare giants. A few blocks 5-20x the median are what sells the scale.

**14. Scree slope and sorting**
Links: https://en.wikipedia.org/wiki/Scree , https://horizon.documentation.ird.fr/exl-doc/pleins_textes/divers19-08/010048761.pdf , https://nhess.copernicus.org/articles/21/1159/2021/index.html
- SEARCH: natural talus is about 35 degrees, *below* the repose angle; most are gentler and concave, flatter at the foot. Coarser stones collect low down. But lidar on Alpine cones (including the Dolomites) found sorting did "not occur on all" cones; rock type controls block size and shape.
- PRIOR: straight upper part 32-37 degrees, foot 10-25 degrees; median size often grows 3-10x from top to foot.
- Take: concave profile, 35 degrees at top falling to below 20; sorting on by default but varied per cone. Cones start at gully mouths. Clasts are angular: slabs from thin beds, cubes from thick ones.

### Snow

**15. Suncups**
Links: https://en.wikipedia.org/wiki/Suncup_(snow) , https://arxiv.org/pdf/physics/0007099 , https://meetingorganizer.copernicus.org/EGU23/EGU23-14338.html
- SEARCH: depth 2-50 cm, spacing 20-80 cm, wider than deep, quasi-periodic, sharp narrow ridges between smooth bowls. Meltwater concentrates dirt in the hollows late on (lidar study). Pattern varies strongly between years.
- Take: cellular (Worley-like) bowls, spacing 0.3-0.7 m, depth/spacing 0.1-0.5 (inference), ridges sharp and slightly irregular. Late in the season put dirt in the hollows; at other times ridges can be the dirty part (PRIOR).

**16. Snow, firn and ice albedo**
Links: https://tc.copernicus.org/preprints/tc-2020-118/tc-2020-118-manuscript-version3.pdf , https://www.frontiersin.org/articles/10.3389/fenvs.2021.757575/full , https://tc.copernicus.org/articles/11/1091/2017/tc-11-1091-2017.xml
- SEARCH: broadband: fresh >0.8, firn ~0.7, bare ice ~0.55. Ageing (grain growth) lowers mostly the near infrared; visible albedo of clean snow barely changes with grain size. Impurities act mostly in the visible. Ice absorption is least at 0.46 um.
- Take: **do not** use 0.7 for old snow in visible RGB. Clean old snow is still ~0.85-0.95 visible; go lower only through dirt. Suggested visible RGB: fresh .96 .97 .98; clean firn .88 .91 .93; ordinary dirty summer patch .60 .58 .54 (PRIOR). Subsurface scattering matters at cm scale: soft shadow edges and slight blue in deep holes.

**17. Dust on snow** (Painter et al. 2012, Colorado)
Links: https://www.inscc.utah.edu/~campbell/snowdynamics/reading/painter_etal_2012.pdf , https://arc.lib.montana.edu/snow-science/objects/ISSW2023_O16.02.pdf
- SEARCH: last-weeks broadband albedo 0.33-0.55 over six years and two sites. End-of-year dust 1 mg/g on average, 4 mg/g in extreme years. Snow cover shortened by about a month.
- Take: a July patch is grey-tan, not white. Dust colour is warm, so blue drops most. Vary it: cleaner where the surface has melted or slid recently, darkest at the thin edge.

**18. Sastrugi, and melt around rocks**
Links: https://arxiv.org/pdf/0812.1920 , https://meetingorganizer.copernicus.org/EGU2017/EGU2017-13225.pdf , https://espace2.etsmtl.ca/30944/1/Baraer-M-2025-30944.pdf
- SEARCH: Antarctic plateau: 0.3 m high at 8 m spacing, or 0.7 m at 13 m; under 0.1 m counted as micro-roughness. Boulders speed snowmelt nearby through emitted heat and by reshaping the surface; measured within centimetres of the rock. No hollow size found.
- PRIOR: melt-out gaps around dark rocks commonly 5-50 cm wide.
- Take: sastrugi belong to wind-packed winter snow; skip them on summer patches and use suncups. Leave a gap round protruding rocks, larger on the sunny side and for larger rocks, and undercut the patch edge.

### Rock colour

**19. Rock reflectance** (Watson 1971 USGS; Badura; Beckert)
Links: https://pubs.usgs.gov/publication/70010345 , https://eprints.nottingham.ac.uk/48985/1/2018_BeckertEtAl.pdf , https://scite.ai/authors/ireneusz-badura-eAAE1z
- SEARCH: limestone reflects more than dolomite from 380 to 1550 nm. Older weathered limestone is darker in the visible (brighter in infrared). Lichen changes both colour and angular behaviour. Lab powder spectra differ a lot from cliff faces. No percentages in the summaries.
- PRIOR visible albedo: fresh limestone .45-.65, weathered .25-.40; dolomite weathered .22-.38; shale .06-.20; sandstone .20-.40.
- Take: base colours should be *darker* than most texture libraries suggest. Fresh rockfall scars are the light/yellowish accents, old faces the grey. Rock is rough and back-scattering; Oren-Nayar or real micro-relief rather than plain Lambert.

**20. Varnish, black streaks and lichen**
Links: https://pmc.ncbi.nlm.nih.gov/articles/PMC7405993/ , https://link.springer.com/article/10.1007/s001140050439 , https://www.frontiersin.org/articles/10.3389/fmicb.2024.1430059/full , https://en.wikipedia.org/wiki/Crustose_lichen
- SEARCH: varnish tens to 100 um thick, rarely >200, growing 1-40 um per 1000 years; iron-rich = red/orange, manganese-rich = black. On pale limestone and dolomite, black "ink stripes" are living cyanobacteria/lichen films that follow water runoff. Crustose lichen covers 5-30% of bare karst outcrops, 30-70% in forested karst (southern China).
- Take: drive black streaks from a water-flow map starting at ledges and seeps, not from noise. Drive orange from overhangs and iron-rich shale bands leaking down. Lichen: absent on fresh scars, scree in motion and long-lying snow margins.

### Forest

**21. Leaf litter: amount and size**
Links: https://pmc.ncbi.nlm.nih.gov/articles/PMC3974784 , https://agris.fao.org/search/en/records/67a0bdf920478411b026a744 , https://pmc.ncbi.nlm.nih.gov/articles/PMC4885939/table/TPV107TB2
- SEARCH: litter layer 2-5 cm thick at four beech sites; annual fall 320-390 g/m2; mean leaf area of common oak 15.2 +/- 1.4 cm2; beech leaf size differs by ~40% between dry and moist stands.
- CALC: at about 60-80 g/m2 per leaf layer (PRIOR), one year is 4-6 full layers of leaves, i.e. roughly 2000-4000 leaves of 15-25 cm2 per square metre.
- PRIOR: beech leaves 5-10 cm long; leaf area within a stand roughly lognormal, sigma ~0.4. Dry leaves curl and twist; wet, older ones lie flat and stuck together.
- Take: at least 5 layers of real leaf shapes near the camera; top layer curled with air gaps and shadows, lower layers flat, darker and broken. Size varied over about 2-3x.

**22. Wet against dry** (Lekner & Dorf 1988; litter studies)
Links: https://www.wgtn.ac.nz/scps/staff/pdf/darkerwhenwet.pdf , https://nvlpubs.nist.gov/nistpubs/Legacy/RPT/nbsreport4322.pdf , https://www.sciencedirect.com/science/article/abs/pii/S0168192399000647
- SEARCH: dry -> wet albedo: sand .182 -> .091 (x0.50), black mould .141 -> .084 (x0.60). Water film causes internal reflection; the simple model is known to be incomplete. Wet leaves reflect less near 650-700 nm. No dry/wet percentage for brown litter was found in two searches.
- PRIOR: dry brown oak/beech litter roughly R .25, G .16, B .09; wet about half, more saturated, plus a sharp gloss.
- Take: wet = albedo x0.5-0.6 (raise colour to a power rather than scaling evenly) + a water coat, n = 1.33. Wetness belongs in hollows, under logs and on lower layers.

**23. Living leaf optics** (Forests 2019; Hohes Holz; leaf-optics reviews)
Links: https://www.mdpi.com/1999-4907/10/10/925 , https://pmc.ncbi.nlm.nih.gov/articles/PMC4885943 , https://sites.bu.edu/cliveg/files/2023/10/leaf-optics-jacquemoud-ustin.pdf
- SEARCH: beech, oak and three other species: absorptance 70-77% (350-720 nm), little sun/shade difference. Mixed German stand over a season: visible-average reflectance 4.6 -> 5.7%, transmittance 9.1 -> 6.4%. Near infrared about 50% each. (The two studies cannot both be right for the same quantity: 100-70..77 leaves 23-30% scattered against ~12-14%; band limits or method differ.)
- PRIOR: green peak at 550 nm: reflect 8-14%, transmit 8-20%; at 650-680 nm: 4-6% and 1-4%; blue 4-5% and ~1%.
- Take: transmittance is about equal to or *above* reflectance in green and yellower in hue. A forest without leaf transmission looks dead. Start: reflect .055 .10 .04, transmit .035 .13 .012 (PRIOR), plus a waxy coat n ~1.4-1.5, roughness .3-.5.

**24. Light under canopy**
Links: https://andrewsforest.oregonstate.edu/sites/default/files/lter/pubs/pdf/pub1134.pdf , https://is.muni.cz/el/sci/jaro2014/Bi0662/um/47273598/_Chazdon_Pearcy_1991_Bioscience_sunflecks.pdf , https://www.researchgate.net/publication/237162995_Seasonal_and_successional_changes_in_light_quality_in_the_understory_of_boreal_forest_ecosystems , https://par.nsf.gov/servlets/purl/10589841
- SEARCH: sunflecks give 37-68% of seasonal understorey light (five temperate and tropical forests); typical fleck lasts 4-6 min. Flecks >120 s are 5% of all but carry >75% of daily fleck light. Red:far-red in shade 0.22-0.41 under clear sky, 0.68-0.95 when overcast (boreal). Broadleaf canopies pass less light than needle-leaved ones. No fleck size in cm found.
- PRIOR: closed beech 1-3% of open light, oak 3-10%, spruce 2-8%; open daylight red:far-red ~1.15-1.2.
- CALC: the sun's disc (0.53 degrees) blurs a gap edge by 0.93 cm per metre of height: canopy at 20 m gives a ~19 cm penumbra, so small gaps make soft round spots 20 cm or more across, much dimmer than full sun. Low sun lengthens them by 1/sin(h).
- Take: use the true sun disc size. Sharp leaf-shaped shadows are right only for leaves within 1-2 m of the ground. Expose for the shade and let the few bright flecks approach clipping (contrast between fleck and shade 10:1-50:1).

**25. Bark, conifers and stands**
Links: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8928865/ , https://www.silvafennica.fi/article/10331 , https://research.fs.usda.gov/silvics/engelmann-spruce , https://www.fs.usda.gov/rm/pubs_series/rm/rp/rm_rp269.pdf , https://bioresources.cnr.ncsu.edu/resources/crown-architecture-and-structural-development-of-young-norway-spruce-trees-picea-abies-karst-a-basis-for-more-realistic-growth-modelling/ , https://researchportal.tuni.fi/en/publications/do-trees-have-constant-branch-divergence-angles/
- SEARCH, bark: ten species, 20 trees each: "soil-like" spectrum rising steadily with wavelength; least variation within a species in the visible. Spruce bark scatters back toward the light. No percentages in the summary. PRIOR: spruce/oak bark .08-.20, beech .15-.30.
- SEARCH, canopy: forest summer albedo .03-.06 visible, .20-.28 near infrared.
- SEARCH, stands: old Colorado spruce stands have 35-100 spruce/acre (CALC 86-247/ha, spruce only), 25-30 m tall, 38-51 cm trunks. Norwegian stands: 163-617 trees/ha from thinned mature to pole stage. Open-grown Norway spruce 24-30 m tall, 7.6-12 m wide (width/height ~.3-.4).
- SEARCH, branches: branching angles 40-70 degrees in young spruce, varying with branch order; branches in whorls, but directions round the trunk look close to random, not a fixed angle.
- PRIOR: closed-stand crowns 3-5 m wide (width/height .12-.20), live crown 40-60% of height; subalpine edge trees narrow spires with crowns to the ground; 4-7 branches per whorl plus smaller ones between.
- Take: distant conifer slope should render at ~3-6% visible reflectance: very dark, nearly black-green against rock at 30%. Mix ages; include dead tops, snags and gaps.

### Water

**26. Clear lake water and shore stones**
Links: https://pubs.usgs.gov/publication/70033212 , https://omlc.org/spectra/water/abs/ , https://oceancolor.gsfc.nasa.gov/files/resources/docs/technical/volivch1err1.pdf , https://frouingroup.ucsd.edu/Aw_Chl/REFRENCES/Smith-Baker-1981.pdf , https://en.wikipedia.org/wiki/Cobble_(geology) , https://images.remss.com/papers/rsspubs/Wentz_JGR_1976_Cox_and_Munk.pdf , https://websites.umass.edu/woodruff/files/2021/09/45_Woodruff_etal_2021_MarineGeology.pdf
- SEARCH: Crater Lake Secchi depth averages 30 m in August (18.1-41.5 m); 1% light depth 80-100 m. Pure water absorption .340 /m at 650 nm. Another table: .011 at 440, .052 at 550 (sea water). Wave slope variance grows linearly with wind, to (tan 16)^2 at 14 m/s. Cobble = 64-256 mm, pebble 4-64 mm. Beaches are often two-humped: sand .25-1 mm plus gravel 10-64 mm, few grains of 1-10 mm.
- PRIOR absorption, pure water: .0092 /m at 450, .0565 at 550, .22 at 600, .62 at 700. Molecular scattering ~.002 /m at 550. Real clear mountain lake: add about .05-.2 /m scattering and .02-.1 /m blue absorption from dissolved matter.
- CALC, two-way transmission straight down in pure water (R 650 / G 550 / B 450): 0.5 m: .71 .95 .99; 1 m: .51 .89 .98; 2 m: .26 .80 .96; 5 m: .03 .57 .91.
- CALC, Fresnel (n = 1.333): 0 deg 2.0%, 45 deg 2.8%, 60 deg 6.0%, 70 deg 13%, 80 deg 35%, 85 deg 58%, 88 deg 80%. Bed looks 1/1.333 = 75% of true depth from above.
- Take: at a standing eye height (1.6 m) the 60-degree line is 2.8 m away and the 80-degree line 9 m away (CALC): stones are visible in the first few metres, then reflection takes over. This gradient is the main realism cue. Wet stones at the waterline: dark band. Caustics on beds under ~1 m. Stones two-humped in size, rounded, half buried in finer gravel, with algae film on the submerged ones.

### Camera

**27. Glare in lenses** (Imatest / Koren; McCann & Rizzi)
Links: https://www.imatest.com/docs/veilingglare , https://www.imatest.com/wp-content/uploads/2018/01/EI2018_Norman_Koren_final_paper.pdf , https://formaurbis.stanford.edu/papers/glare_removal/glare_removal.pdf
- SEARCH: glare limits real dynamic range more than the sensor does. Measured short-range veiling glare .187% for a fine lens, .130% for a consumer zoom (55-58 dB). These tests miss long-distance glare.
- PRIOR: whole-field veiling glare index 1-3% for good lenses, more for old ones.
- Take: add ~.3-1% of the frame's mean light over the whole image plus a wide, weak blur tail. With snow or sky in frame, blacks can never be zero.

**28. Vignetting, sharpness, noise, tone curve, snow exposure**
Links: https://www.lenstip.com/301.8-Lens_review-Nikon_Nikkor_AF-S_24_mm_f_1.4G_ED_Vignetting.html , https://www.lenstip.com/436.8-Lens_review-Canon_EF_24-70_mm_f_4L_IS_USM_Vignetting.html , https://imatest.com/docs/sharpness/diffraction-and-optimum-aperture , https://clarkvision.com/reviews/evaluation-canon-5diii/index.html , https://docs.rs/crate/zentone/0.1.0/source/src/curves.rs , https://luminous-landscape.com/exposing-snow
- SEARCH: 24 mm f/1.4 corners -2.25 EV wide open; a 24-70 f/4 only -.33 EV; a 24-70 f/2.8 at 24 mm goes 42% -> 28% -> 11% loss at f/2.8, f/4, f/5.6. Full well 68,900 electrons and ~35 e apparent read noise at base ISO (Canon 5D III). Sunlit snow is 1.5-2 stops above mid grey; use +1 to +1.5 to keep texture, up to +2 or more by other advice. A common film-like curve (Hable) uses white point 11.2.
- CALC: a perfect f/8 lens reaches 225 lp/mm cutoff and ~90 lp/mm at 50% contrast; real corners are lower.
- PRIOR: read noise of modern sensors 2-5 e at base ISO; pixel gain spread ~.5-1%.
- Take: landscape at f/8: corners -.2 to -.4 EV; blur of about .5-.7 pixel sigma so edges are not computer sharp; noise = sqrt(signal) + read noise, applied before the tone curve. Place mid grey .18 so sunlit clean snow (.9) lands 2.3 stops above it (CALC log2(.9/.18)) in the shoulder, not at clip.

### Production and game practice

**29. Physical light units** (Frostbite, Lagarde & de Rousiers 2014)
Links: https://blog.selfshadow.com/publications/s2014-shading-course/frostbite/s2014_pbs_frostbite_slides.pdf , https://ea.com/frostbite/news/moving-frostbite-to-pb , https://colour-science.org/posts/physical-lighting-quantities-tying-both-ends
- SEARCH: sun ~100,000 lux, sky ~20,000 lux; checked with the Sunny-16 rule; exposure from aperture, shutter, ISO and a lens loss factor. Daylight EV100 roughly 13-15; ~16 for sunlit snow or sand.
- Take: render in lux and nits, set exposure as a camera does, and fail the build if a sunlit grey card is not near EV100 15.

**30. Quixel "Rebirth"**
Links: https://www.unrealengine.com/en-US/spotlights/quixel-creates-real-time-photoreal-cinematic-rebirth-in-ue4 , https://80.lv/articles/003qxl-quixels-rebirth-making-a-real-time-photorealistic-cinematic
- SEARCH: three artists; one month in Iceland, >1000 scans; Alaska terrain data for base shapes; erosion-type masks drive the ground mix; fog and fog cards; one artist per shot; camera moved by a tracked physical rig.
- Take: believability came from *one consistent place* plus haze and a real camera. Our substitute for scans is measured numbers from one named region, never a mix of regions.

**31. Horizon Zero Dawn placement; Red Dead 2 atmosphere; Nanite foliage**
Links: https://www.guerrilla-games.com/read/gpu-based-procedural-placement-in-horizon-zero-dawn , https://advances.realtimerendering.com/s2019/index.htm , https://www.pcgamer.com/hardware/the-witcher-4s-leafy-glory-is-all-down-to-epics-nanite-foliage-and-largely-so-is-the-fact-it-can-run-ray-traced-at-60-fps-on-a-lowly-ps5
- SEARCH: Horizon: >500 asset types, >100,000 objects in view, painted maps + "ecotopes" that control plants, colour, weather and sound; deterministic, layered dithering. Red Dead 2 (SIGGRAPH 2019): one joined solution for sky, clouds and fog, with artists hand-placing some fog. Nanite foliage: each leaf and needle is real geometry close up, clusters become voxels far away.
- Take: density maps from physical causes (slope, wetness, light, soil depth) then blue-noise dithering with layers that exclude each other. For far trees keep total leaf *area* and opacity when simplifying, or distant woods go thin and pale.

**32. Disney (Moana island) and Weta forests**
Links: https://disneyanimation.com/resources/moana-island-scene/ , https://diglib7.eg.org/bitstream/handle/10.2312/sr20191223/073-075.pdf , https://www.sci.utah.edu/~wald/Publications/2020/moana/moana.pdf , https://www.cgw.com/Press-Center/Web-Exclusives/2017/Growing-a-CG-Forest.aspx , https://www.wetafx.co.nz/assets/Uploads/PDFs/plantsPaper.pdf
- SEARCH: Moana: ~90 million unique polygons, 5 million curves, >28 million instances (another count: 39.3 million), >15 billion primitives expanded; small debris and rocks are instances too. Weta's Totara grows whole stands in competition, then artists pick a good spot; branches, not trees, are the instanced unit.
- Take: instance at branch level, with whole-tree shape unique. Grow plants competing for light. Search the generated world for a good viewpoint instead of composing one by force.

**33. What makes nature look fake** (DeadWood 2024; matte painters)
Links: https://pubs.cs.uct.ac.za/id/eprint/1689/ , https://people.cs.uct.ac.za/~jgain/wp-content/papercite-data/pdf/peytavie2024.pdf , https://www.creativebloq.com/audiovisual/get-started-matte-painting-9134699 , https://www.creativebloq.com/art/digital-art/how-to-structure-a-matte-painting-to-create-a-cinematic-environment-game-concept-or-personal-illustration , https://texture-tiling-notes.neocities.org/blog/why-clean-textures-often-look-fake-in-3d-renders
- SEARCH: forced-choice test with 116 people: adding dead wood (snags, logs) raised believability; adding more model variants per species did **not**. Matte painters: distant land takes on the tint of the air; separate near, middle and far by contrast and edges; perspective cannot be faked. Texture artists (blog level): higher resolution without variation only repeats the same thing more clearly.
- Take: spend effort on decay, litter and damage before extra tree models.

---

## Part 2. Photo references

**Every entry: link found by search, picture not opened.** Descriptions are what the search text says; "not stated" is used where light or lens were not given. Entries marked (weak) match only part of the scene.

### A. Mountain valley, layered cliffs, scree, old snow
1. https://commons.wikimedia.org/wiki/Category:Cadini_di_Misurina : category holding "scree slopes and rock towers in summer" and "snowfield in a gully between rock towers" (4032x3024 each), Dolomites; light, lens not stated. Best match.
2. https://commons.wikimedia.org/wiki/File:Dolomites_in_Italy,_2011.JPG : Monte Pelmo from the west; light, lens not stated.
3. https://commons.wikimedia.org/wiki/File:Brenta_group_and_Brenta_valley_from_NW.jpg : Brenta group and valley from the north-west (title only).
4. https://commons.wikimedia.org/wiki/File:Dolomites_-_San_Candido_area_-_(11059285755).jpg : Dolomites near San Candido (title only).
5. https://www.pexels.com/photo/dolomites-on-mountain-11849234/ : rugged Dolomites under a cloudy sky with visible snow patches, 5464x3640. Good match, overcast light.
6. https://www.flickr.com/photos/141467272@N04/54820633038/ : Canadian Rockies between Banff and Jasper; search text on Banff images mentions alternating limestone and shale; light not stated.
7. https://www.flickr.com/photos/125173583@N07/19254396200 : glaciers in Banff National Park (title only).
8. https://commons.wikimedia.org/wiki/File:Parker_Ridge_from_Icefields_Parkway.jpg : Parker Ridge, Icefields Parkway (title only).
9. https://commons.wikimedia.org/wiki/File:Icefield_Parkway_Scenery_-_Rocky_Mountains_-_Alberta_-_Canada_-_02.jpg : parkway scenery, f/4, 7.1 mm focal length (small-sensor camera).
10. https://commons.wikimedia.org/wiki/File:Granite_Striations_on_Cliff_Face_-_Icefield_Parkway_-_Rocky_Mountains_-_Alberta_-_Canada.jpg : banded cliff face, f/4, 1/640 s, ISO 125, 16.5 mm. The title says "granite", which is doubtful there.
11. https://serc.carleton.edu/details/images/182391.html : Chinese Wall, Bob Marshall Wilderness, a ~300 m limestone cliff; no caption detail.
12. https://serc.carleton.edu/details/images/6212.html : aerial photograph of the Chinese Wall, Montana.
13. https://www.summitpost.org/chinese-wall/223156/c-222426 : Chinese Wall; a comment says snow had not fully melted.
14. https://realphotographersforum.com/threads/along-the-chinese-wall.1594 : north end of the wall, September 2010, after a day of snow and one of low cloud.
15. https://commons.wikimedia.org/wiki/File:Maroon_Bells,_Colorado.jpg : Maroon Bells, Elk Mountains (layered sedimentary peaks: PRIOR); light not stated.
16. https://www.usgs.gov/media/images/a-photo-a-talus-cone : a talus cone (weak: setting not stated).

### B. Temperate forest floor, mossy log, ferns, litter
1. https://unsplash.com/photos/logs-lie-on-the-forest-floor-with-ferns-PpyAqJihcsU : logs and ferns, moss-covered forest, Seattle Arboretum.
2. https://unsplash.com/photos/fallen-logs-lie-in-a-mossy-forest-floor-Ct-ic7Clk4k : fallen logs across a mossy floor, Katowice, Poland; Sony camera.
3. https://unsplash.com/photos/fallen-tree-trunk-in-forest-kzxr8Dzpagw : fallen trunk and ferns, black and white, Fujifilm. Useful for tone only.
4. https://www.pexels.com/photo/sunlit-forest-floor-with-moss-and-ferns-40339193/ : sunlit floor with moss and ferns, Miesbach, Germany.
5. https://commons.wikimedia.org/wiki/File:Moss_covered_log,_Knighton_Wood_-_geograph.org.uk_-_711237.jpg : moss-covered log, 2008; light not stated.
6. https://commons.wikimedia.org/wiki/File:Moss_covered_log_near_Millyford_Bridge,_New_Forest_-_geograph.org.uk_-_298399.jpg : moss-covered log, New Forest, 2006.
7. https://www.geograph.org.uk/photo/145664 : Wistman's Wood, moss, ferns and lichens among oaks.
8. https://www.geograph.org.uk/photo/6999110 : decaying silver birch log with moss and fungi, Egypt Woods, 2021.
9. https://commons.wikimedia.org/wiki/File:Leaf_on_a_Mossy_Log_(49050984206).jpg : close view, a leaf on a mossy log, 2019.
10. https://www.flickr.com/photos/kirklougheed/20519954472 : nurse log, Hoh rain forest, moss-covered young tree on a fallen log.
11. https://www.flickr.com/photos/buffdawgus/41357056095 : Hall of Mosses trail, floor covered with ferns.
12. https://www.sampleshots.com/flickr-photos/53395844052/ : beech woodland photo surfaced for a mossy-trunk search; two results of that search are described as a mossy beech trunk with a carpet of fallen leaves (Burrator, Devon) and russet leaves (New Forest), but which is which was not clear.
13. https://unsplash.com/photos/fallen-tree-on-a-forest-path-with-moss-FrRDa9jH5_c : fallen tree with moss on a forest path (title only).
14. https://commons.wikimedia.org/wiki/Category:Nurse_logs : category of nurse logs, many pictures.
15. https://www.geograph.org.uk/tagged/moss+covered : 31 images tagged "moss covered", Britain and Ireland.

### C. Lake shore, stones in clear water, far wooded slopes
1. https://www.mickeyshannon.com/photo/sunrise-over-lake-mcdonald/ : pebbles under clear water at sunrise, orange mackerel cloud, polarizer used. Best described.
2. https://www.flickr.com/photos/daveynin/36633191384 : "Colorful rocks under the water", Lake McDonald.
3. https://www.flickr.com/photos/herosjourneymythology45surf/51380784334 : Lake McDonald coloured rocks, Fuji GFX100 medium format (likely heavily graded).
4. https://photocontest.smithsonianmag.com/photocontest/detail/lake-mcdonald-in-glacier-national-park-1 : contest photo; search text says afternoon summer sun reveals the rocks for only a few minutes.
5. https://www.nps.gov/places/north-lake-mcdonald-view.htm : park page, multi-coloured pebble shore and lake view.
6. https://www.usgs.gov/media/images/usgs-recreatewithusgs-2023-photo-contest-winner-serene-spot-category : contest winner surfaced for the Lake McDonald search; scene not stated.
7. https://unsplash.com/photos/a-lake-with-rocks-in-the-water-and-mountains-in-the-background-nRL2v4K5X7w : Lake Tahoe, winter, low sun, Canon EOS R5.
8. https://unsplash.com/photos/clear-lake-water-with-large-rocks-and-distant-mountains-sXxuNpj7t-k : clear lake water, large rocks, distant mountains.
9. https://unsplash.com/photos/clear-blue-lake-water-with-scattered-rocks-and-distant-mountains-yWmHLzthnHU : clear blue water, scattered rocks, distant mountains.
10. https://www.flickr.com/photos/jeffclow/6335819732 : "Clear Water at Jenny Lake", Tetons.
11. https://www.pexels.com/photo/a-mountain-lake-surrounded-by-mountains-and-rocks-27918003/ : mountain lake in rocky ground, clear sunny day, Italy (attribution inferred from order of results).
12. https://www.flickr.com/photos/brewbooks/3114081241 : "Keeping It Clear - Lake Tahoe".
13. https://commons.wikimedia.org/wiki/File:Adrift,_listless,_unmoored_-_Wast_Water.jpg : Wast Water; search text mentions pebbles and reflections in clear water.
14. https://www.geograph.org.uk/tagged/wooded+shoreline : 18 images tagged "wooded shoreline", several of Ullswater.
15. https://paulreiffer.com/?p=76078 : article showing unmanipulated Lake McDonald stones. Search text warns that straight pictures look mainly brown and grey. **Use this as the colour check.**

---

## Part 3. Numbers to use directly

| # | Quantity | Value | Range | Source | Label |
|---|---|---|---|---|---|
| 1 | Sun:sky on flat ground, sun 60 deg | 5.7 | 4-7 | 1 | CALC; 4 and 7 SEARCH |
| 2 | Sun:sky, sun 30 deg | 3.6 | 3-5 | 1 | CALC |
| 3 | Sun:sky, sun 10 deg | 0.9 | 0.6-1.3 | 1 | CALC |
| 4 | Open-shade colour temperature | 8500 K | 7000-10,000 | 2 | SEARCH |
| 5 | Clear blue sky colour temperature | 15,000 K | 12,000-27,000 | 2 | SEARCH |
| 6 | Rayleigh scattering RGB, sea level | 5.8, 13.6, 33.1 e-6 /m | - | 4 | PRIOR |
| 7 | Scale height, Rayleigh / Mie | 8 km / 1.2 km | - | 4 | SEARCH |
| 8 | Extinction, clean mountain air (green) | 15 /Mm (260 km range) | 10-30 | 5 | 10 = SEARCH; rest PRIOR |
| 9 | Image power-spectrum slope | 2.0 | 1.5-2.6 (1 s.d.) | 6 | SEARCH |
| 10 | Bed thickness, spread of ln | 0.8, lognormal mixture | 0.6-1.0 | 9 | shape SEARCH; value PRIOR |
| 11 | Limestone cycle thickness | 5-6 m | - | 10 | SEARCH |
| 12 | Beds that pinch out sideways | 22% | - | 10 | SEARCH |
| 13 | Joint spacing / bed thickness | 1.0 | 0.8-1.2 (0.3-3 wide) | 11 | SEARCH (wide: PRIOR) |
| 14 | Hurst exponent, rock faces | 0.7 | 0.58-0.8 | 12 | 0.58 SEARCH; rest PRIOR |
| 15 | Talus slope, upper part | 35 deg | 32-37; foot 10-25 | 14 | 35 SEARCH; range PRIOR |
| 16 | Suncup spacing / depth | 50 cm / 15 cm | 20-80 / 2-50 | 15 | ranges SEARCH |
| 17 | Albedo, whole spectrum: fresh / firn / ice | .80+ / .70 / .55 | - | 16 | SEARCH |
| 18 | Albedo, clean old snow, visible RGB | .88 .91 .93 | .85-.95 | 16 | PRIOR |
| 19 | Albedo, dusty late snow, whole spectrum | .45 | .33-.55 | 17 | SEARCH |
| 20 | Visible albedo: weathered limestone / dolomite / shale / sandstone | .32 / .28 / .12 / .30 | .25-.40 / .22-.38 / .06-.20 / .20-.40 | 19 | PRIOR (order limestone > dolomite SEARCH) |
| 21 | Crustose lichen cover | 15% open, 50% in forest | 5-30, 30-70 | 20 | SEARCH |
| 22 | Litter depth; yearly fall | 3 cm; 350 g/m2 | 2-5; 320-390 | 21 | SEARCH |
| 23 | Oak leaf area | 15 cm2 | +/-1.4 on the mean | 21 | SEARCH |
| 24 | Wet/dry albedo factor | 0.55 | 0.50-0.60 | 22 | SEARCH (sand, mould) |
| 25 | Green leaf RGB, reflect; transmit | .055 .10 .04; .035 .13 .012 | +/-40% | 23 | PRIOR |
| 26 | Light under closed broadleaf canopy | 2% of open | 1-5% | 24 | PRIOR |
| 27 | Sunfleck share of understorey light | 50% | 37-68% | 24 | SEARCH |
| 28 | Penumbra width | 0.93 cm per m of height | - | 24 | CALC |
| 29 | Forest canopy albedo, visible | .04 | .03-.06 | 25 | SEARCH |
| 30 | Spruce crown width / height, closed; open-grown | .16; .35 | .12-.20; .3-.4 | 25 | PRIOR; SEARCH |
| 31 | Conifer stand density, mature | 400 /ha | 160-620 | 25 | range SEARCH |
| 32 | Pure water absorption 650 / 550 / 450 nm | .34 / .057 / .009 per m | - | 26 | .34 SEARCH; rest PRIOR |
| 33 | Water reflection at 0 / 60 / 80 / 85 deg | 2 / 6 / 35 / 58 % | - | 26 | CALC |
| 34 | Shore stones | 10-64 mm gravel + 64-256 mm cobbles | gap at 1-10 mm | 26 | SEARCH (sea beaches) |
| 35 | Veiling glare added to frame | 0.5% of mean | 0.13-3% | 27 | .13-.19 SEARCH; rest PRIOR |
| 36 | Corner darkening at f/8 | -0.3 EV | -0.1 to -0.5 | 28 | inferred from SEARCH |
| 37 | Snow above mid grey, exposure shift | +1.5 EV | +1 to +2 | 28 | SEARCH |
| 38 | Sun / sky illuminance, high sun | 100,000 / 20,000 lux | EV100 13-16 | 29 | SEARCH |

## Known gaps
- Nothing was opened in full, so no table from any paper has been checked at source.
- Not found by search: forest against mountain spectral slopes; Hurst exponent of weathered cliffs; limestone clast median size; rock and brown-litter reflectance percentages; sunfleck size; melt hollow size; closed-stand spruce crown width; lake-specific cobble sizes; Hillaire coefficients.
- First papers to open if network access is ever allowed: Watson 1971 (rock), NBS report 4322 (white oak leaves wet and dry), Mendeley bark spectra pwfxgzz5fj, Torralba & Oliva 2003, Fliflet 2018 thesis (spruce crowns), Painter 2012.
