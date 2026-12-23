# Measured laws for a procedural galaxy renderer (external view)

Compiled 2026-12-23.

## READ THIS FIRST: how far to trust it

**No paper was opened in full.** arxiv.org, export.arxiv.org, ui.adsabs.harvard.edu and par.nsf.gov are not reachable under this session's network settings; other hosts were not tried after that. Every number came through web-search extracts of the pages linked below. So there are no `READ` entries. Codes:

- **ABSTRACT** = number appears in an extract of the paper's own abstract.
- **BODY-EXTRACT** = number appears in an extract of the paper's own text; surrounding context not checked.
- **SECONDHAND** = number quoted by another paper, review, or search summary.
- **PRIOR** = recalled, or needed as glue; no source seen. Check before relying on it.
- **DERIVED** = my arithmetic from the numbers above it.
- **MIXED** = a statistical sample that contains, or may contain, galaxies on the forbidden list and cannot be separated without the tables. Membership was judged partly from memory. Where a clean alternative exists, it is given and preferred.

To verify: allow `arxiv.org` in the network settings and check the rows marked "CHECK" first.

---

## 1. Feathers and spurs

**1.1 An HST Archival Survey of Feathers in Spiral Galaxies**, La Vigne, Vogel & Ostriker 2006. https://arxiv.org/abs/astro-ph/0606761 . ABSTRACT. MIXED (trend only is used)
- 223 spirals examined; feathers are common in Sb-Sc, not clearly defined in Scd-Sd.
- Spacing falls as gas surface density rises (consistent with gravitational instability); spacing therefore grows with radius (second part SECONDHAND, from 1.3 and 1.4).
- Large scatter in spacing / Jeans length.

**1.2 A high pitch angle structure in the Sagittarius Arm**, (authors not shown) 2021, A&A. https://www.aanda.org/articles/aa/full_html/2021/07/aa41198-21/aa41198-21.html . SECONDHAND (summarises Elmegreen 1980 and La Vigne 2006). MIXED
- Pitch angle 40-80 deg, mean ~60 deg. Length 1-5 kpc. Separation ~300-800 pc.
- Another extract gives Elmegreen's average as ~50 deg *relative to the arm*. Which reference (arm or circle) each figure uses is not settled. CHECK.

**1.3 Physical origin and properties of arm spurs/feathers (wiggle instability)**, Mandowara, Sormani, Sobacchi & Klessen 2022. https://arxiv.org/abs/2110.04108 . ABSTRACT
- Separation decreases with lower sound speed, stronger spiral potential, smaller interarm distance. Reproduces the observed range of spacing.

**1.4 Feathering Instability of Spiral Arms II**, 2014 (authors not shown). https://arxiv.org/abs/1407.5215 . BODY-EXTRACT
- Most unstable wavelength ~530 pc in an M51-like model.

**1.5 PAWS: The Role of Spiral Arms in Cloud and Star Formation (M51)**, Schinnerer et al. 2017. https://arxiv.org/abs/1701.02184 . BODY-EXTRACT
- One arm segment hosts nine gas spurs. Mean spur gas surface density ~100 Msun/pc^2, peaks 400-500.
- "Basically all" large H II complexes in the field sit on spurs: place the big pink regions at spur roots / along spurs, not evenly along the arm.
- DERIVED contrast: with N_H/A_V = 1.8-2.2e21 cm^-2 mag^-1 (PRIOR), 100 Msun/pc^2 of H2 is A_V ~4-6 mag through the whole layer on the cloud scale. The *visible* contrast is much less because half the stars lie in front (see 12.7).

**Not found:** a directly measured optical contrast for feathers.

---

## 2. Arms: offsets, contrast, pitch, kinks, asymmetry

**2.1 Geometric Offsets Across Spiral Arms in M51**, Louie, Koda & Egusa 2013. https://arxiv.org/abs/1301.2601 . ABSTRACT
- CO to H-alpha: mostly positive (H-alpha downstream), large, ordered, substantial scatter. H I to H-alpha: small offsets (H I is partly gas dissociated by young stars). Measured only over r ~40-130 arcsec.

**2.2 Gas and stellar spiral arms and their offsets in M51**, Egusa et al. 2017. https://arxiv.org/abs/1610.06642 . BODY-EXTRACT
- The two arms behave differently: one shows radially ordered offsets, the other does not. Do not mirror the arms.
- Quotes Egusa et al. 2009 (https://arxiv.org/abs/0904.3121): star-formation delay t_SF = 7.1 +/- 0.5 Myr on the inner arm of M51 (SECONDHAND).

**2.3 Azimuthal offsets in spiral arms of nearby galaxies**, 2025, A&A. https://arxiv.org/abs/2509.01668 . BODY-EXTRACT. MIXED (probably PHANGS-based; background only)
- Same order of delay: roughly 2-12 Myr. **Use the M51 value instead.**

**2.4 M51 dust lane to clusters**, Chandar et al. 2017, as cited in https://arxiv.org/abs/1911.06798 and https://arxiv.org/abs/2106.15761 . SECONDHAND
- Dust lane (inner/concave edge) to bright young clusters (<6 Myr): ~220 pc. Young clusters to clusters of 100-400 Myr: ~1 kpc further.
- Caveat: Shabani et al. 2018 (https://arxiv.org/abs/1805.05643, BODY-EXTRACT) find **no** cluster age gradient across M51's arms. Make the old-star offset an adjustable parameter.

**Offset law (kinematics; DERIVED):**
`d_perp = |Omega(R) - Omega_p| * R * t * sin(pitch)`
Check: R = 3 kpc, V = 200 km/s, Omega_p = 40 km/s/kpc (PRIOR), t = 7.1 Myr, pitch 20 deg gives 580 pc in azimuth, ~200 pc across the arm: agrees with 220 pc. Offset is zero at corotation and changes sign outside it.

**2.5 Grand Design and Flocculent Spirals in S4G**, Elmegreen et al. 2011. https://arxiv.org/abs/1106.4840 . BODY-EXTRACT. MIXED
- Arm-interarm contrast `A = 2.5 log10( I_arm / mean(I_interarm) )`: about 0.93 mag (B), 0.81 (I), 0.99 (3.6 um), scatter 0.3-0.5 mag. Whether these averages are for the whole sample or a sub-sample is not clear. CHECK.
- Grand design and multi-arm contrasts exceed flocculent ones. A review summarises the range as 0.3-1.3 mag.

**2.6 Flocculent galaxies in K**, Elmegreen et al. 1999, AJ 118, 2618. https://iopscience.iop.org/article/10.1086/301127/pdf . BODY-EXTRACT
- Contrast **increases with radius** in both classes; far smaller in flocculents. Grand-design K contrast range 1.5-6.3 (0.44-2 mag), quoted from earlier work.
- M51 in K: factor 2-3 (Rix & Rieke 1993; SECONDHAND via https://arxiv.org/abs/2110.05615).
- Colour rule (SECONDHAND, same review): B and I contrasts are about equal for grand-design/multi-arm; flocculent contrast is much larger in B than in the red.

**2.7 A multiwavelength study of spiral structure I (SDSS, 155 galaxies)**, Savchenko et al. 2020. https://arxiv.org/abs/2001.09110 . ABSTRACT/BODY-EXTRACT. MIXED
- Mean pitch 14.8 +/- 5.3 deg. Mean arm width 0.14 +/- 0.05 r25 in r; grand design 0.16 +/- 0.04 r25 (last value SECONDHAND).
- 86% of spirals have arms that **widen outward**.
- Pitch variation along an arm (sigma/mean): 0.56 +/- 0.25, quoted there from earlier work; smallest in the most prominent spirals.

**2.8 Galaxies decomposition with spiral arms I (29 S4G galaxies)**, Chugunov et al. 2024. https://arxiv.org/abs/2311.01848 . ABSTRACT. MIXED
- Arms carry 10-25% of the light in most galaxies, up to >45%. On star-only images arms are 0.78 mag less contrasted and 50% wider.

**2.9 Same, II: M51**, Marchuk et al. 2024. https://arxiv.org/abs/2402.08531 . ABSTRACT/BODY-EXTRACT
- Arms carry ~60% of UV and FIR light, >=30% in the other bands (M51 is extreme).

**2.10 Pitch angle vs wavelength**, Yu & Ho 2018, ApJ 869, 29. https://iopscience.iop.org/article/10.3847/1538-4357/aaeacd . ABSTRACT/SECONDHAND
- Only a *mild* decrease of pitch from red to blue; almost no 3.6 um vs optical difference. Pour-Imani et al. 2016 report much larger differences, with opposite sign (disputed). **Use one pitch for all bands; let offsets (2.1-2.4) do the work.**

**2.11 Characteristics of Spiral Arms in Late-type Galaxies**, Honig & Reid 2015, as cited in https://arxiv.org/abs/2502.14989 and https://academic.oup.com/mnras/article/450/4/4277/1748744 . SECONDHAND. MIXED (4 galaxies incl. one forbidden; only M51 and general statements used)
- Arms are chains of ~5 kpc segments, each with its own pitch, joined with abrupt changes (kinks). M51: each arm has a segment whose pitch even reverses sign. No systematic pitch trend with radius. Fitted widths up to ~1 kpc.

**2.12 Lopsidedness**: Zaritsky & Rix 1997 (https://ui.adsabs.harvard.edu/abs/1997ApJ...477..118Z , ABSTRACT); review Jog & Combes 2009 (https://arxiv.org/abs/0811.1101 , BODY-EXTRACT). MIXED
- m=1 amplitude A1/A0 ~0.1 on average at 1.5-2.5 scale lengths; ~30% of spirals reach >=0.2; amplitude increases with radius.

---

## 3. Associations, star complexes, clustering

**3.1 Hierarchical star formation in M33**, Bastian et al. 2007. https://arxiv.org/abs/0706.0495 . BODY-EXTRACT
- Luminosity function `N dL ~ L^-alpha dL`, alpha = 2.00 +/- 0.03. No characteristic size; the observed size distribution is log-normal only through selection. Mean diameters quoted for M33 (200 pc; 60-100 pc) depend on resolution.

**3.2 Association sizes**, 1996. https://arxiv.org/abs/astro-ph/9606050 . BODY-EXTRACT. MIXED (the paper's main target is forbidden; only the following used)
- Diameter peak ~40-80 pc in the LMC, SMC, M33 and NGC 6822; ~110 pc in M31.

**3.3 Hierarchical star formation across NGC 6503**, Gouliermis et al. 2015. https://arxiv.org/abs/1506.03928 . BODY-EXTRACT
- Projected fractal dimension D2 = 1.64 +/- 0.03 (number-size) and 1.31 +/- 0.16 (size distribution). Size distribution `N(>R) ~ R^-D2`. Mean structure size ~86-128 pc by detection setup (review https://arxiv.org/abs/1806.11541 ; which row is which is unclear).

**3.4 VMC survey: young structures in the Magellanic Clouds**, 2018/2022. https://arxiv.org/abs/1804.01652 , https://arxiv.org/abs/2202.09267 . BODY-EXTRACT
- D2 = 1.48 +/- 0.03 (extract does not say for certain which Cloud), consistent with supersonic turbulence.

**3.5 Young clusters and molecular clouds in M51**, Grasha et al. 2019. https://arxiv.org/abs/1812.06109 . ABSTRACT/BODY-EXTRACT
- Two-point correlation `1 + w(r) ~ r^alpha`: alpha = -0.28 +/- 0.04 (youngest clusters), -0.09 +/- 0.03 (clouds). Random after ~100 Myr. Clusters lose their birth clouds after ~6 Myr.

**3.6 Young clusters in NGC 7793**, Grasha et al. 2018. https://arxiv.org/abs/1808.02496 . BODY-EXTRACT
- alpha = -0.35 +/- 0.02; correlation length ~200 pc.
- (The six-galaxy mean of Grasha et al. 2017, https://arxiv.org/abs/1704.06321, includes a forbidden galaxy and is **not used**.)

**3.7 Clusters and clouds in M33 and M31**, 2023. https://arxiv.org/abs/2305.03618 . ABSTRACT/BODY-EXTRACT
- Clusters <10 Myr are correlated at separations <200 pc; older ones are not. Correlation is lost at ~100 pc in M33, ~1000 pc in M31.

**3.8 Fading of structure with age**: LMC, Bastian et al. 2009 (https://arxiv.org/abs/0810.3190): erased in ~175 Myr. SMC, Gieles et al. 2008 (SECONDHAND, same page): ~75 Myr. ABSTRACT
- Both are about one galaxy crossing time; small scales mix first.
- On the Dispersal of Young Stellar Hierarchies, 2017 (https://arxiv.org/abs/1712.05967, BODY-EXTRACT): correlation slope flattens with age, flat at ~100 Myr.
- Characteristic Scales in Stellar Clustering, 2008 (https://arxiv.org/abs/0804.4607, SECONDHAND): clustering weakens beyond ~1 kpc in the LMC and M31, ~300 pc in M33.

**Fading law to use (DERIVED):** `alpha(t) = alpha0 * max(0, 1 - log10(t/5 Myr)/log10(100/5))`, alpha0 = -0.3 for clusters; for a point process of young stars D2 = 2 + alpha, i.e. alpha0 ~ -0.5 (D2 ~1.5). Equivalent: diffuse positions by sigma = v t with v ~ 2-5 km/s (PRIOR; 1 km/s x 1 Myr = 1.02 pc).

**3.9 Beads on a string**: Efremov, chains of star complexes (M31), https://arxiv.org/abs/1002.4555 . SECONDHAND
- M31 NW arm: complexes of ~0.6 kpc, spacing 1.1-1.2 kpc.
- Elmegreen & Elmegreen 1983 (SECONDHAND, MIXED): spacing 1-4 kpc, ~5 per string, spacing-to-size ratio 3.1 +/- 1.2 (definition not clear; CHECK).

---

## 4. H II regions

**4.1 H II Region Luminosity Function of M51 (HST)**, Lee, Hwang & Lee 2011. https://arxiv.org/abs/1104.3669 . ABSTRACT/BODY-EXTRACT. **Best single source.**
- `dN/dL ~ L^alpha`: alpha = -1.42 below L_b = 10^37.1 erg/s, -2.25 above. Faint slope is steeper between arms.
- Size: `L ~ D^3.04+/-0.01`; size function has a break at D ~30 pc, index `2 + 3*alpha` with alpha negative (paper writes it as 2 - 3 alpha, positive alpha).
- DERIVED: size indices -2.26 (small), -4.75 (large). Joining the two breaks: `L(Ha) = 10^37.1 (D/30 pc)^3.04` erg/s, so 10^38 -> 59 pc; 10^39 -> 127 pc; 10^40 -> 270 pc.

**4.2 Properties of H II regions of M51 and NGC 4449**, Gutierrez, Beckman & Buenrostro 2011. https://arxiv.org/abs/1101.2614 . ABSTRACT
- Flatter: L ~ D^2.29; density falls with size. (Sets the uncertainty: exponent 2.2-3.0.)

**4.3 Luminosity function in 30 galaxies**, Kennicutt, Edgar & Hodge 1989. https://ui.adsabs.harvard.edu/abs/1989ApJ...337..761K . ABSTRACT. MIXED
- N(L) ~ L^(-2 +/- 0.5). Early-type spirals: fewer regions, steeper, bright-end cutoff. Type-II break ~10^38.7 erg/s (SECONDHAND).

**4.4 A New Catalog of H II Regions in M31**, Azimlu et al. 2011. https://arxiv.org/abs/1108.4044 . ABSTRACT
- 3691 regions; slope -2.52 +/- 0.07 above 10^36.7 erg/s. Interarm: 40% of regions but 14% of light. ~65% diffuse ionised gas is *assumed* for the total.

**4.5 Diameters** `N(>D) = N0 exp(-D/D0)` (whether cumulative or differential varies): D0 = 217 pc in NGC 6384 (https://arxiv.org/abs/0803.4502), 200 +/- 7 pc in NGC 3389 (https://arxiv.org/abs/astro-ph/0306153), 34 pc in dwarf WLM (https://ui.adsabs.harvard.edu/abs/1994AAS...184.4802H/abstract). ABSTRACT/BODY-EXTRACT
- Older ground-based values run large through blending. Prefer 4.1.

**4.6 Shells**: Relano & Beckman 2005, quoted in Relano & Kennicutt 2009, https://arxiv.org/abs/0905.1158 . SECONDHAND
- Shells expand at 40-90 km/s (mean 50-60); typical observed shell radius ~200 pc.

**4.7 H-alpha morphologies of star clusters (LEGUS)**, Hannon et al. 2019. https://ui.adsabs.harvard.edu/abs/2019MNRAS.490.4648H/abstract . ABSTRACT
- Compact H II at ~3 Myr, partly open shell at ~4 Myr, none after ~5 Myr; clearing takes <~1 Myr. Gives the picture rule: *pink blob -> pink ring with blue centre -> plain blue cluster*.

---

## 5. Bars

**5.1 AINUR: Atlas of Images of Nuclear Rings**, Comeron et al. 2010. https://arxiv.org/abs/0908.0272 . ABSTRACT. MIXED
- 113 rings. Maximum ring radius = 1/4 bar radius. Stronger bars host smaller rings. Ring ellipticity 0-0.4. Ring position angle relative to the bar is almost random.

**5.2 Mass profile and shape of bars in S4G**, Kim et al. 2015. https://arxiv.org/abs/1411.4650 . ABSTRACT/BODY-EXTRACT. MIXED
- 144 bars. Bar Sersic index n: bulge-dominated galaxies ~0.30 (flat), disc-dominated ~0.85 (near exponential). Switch at log M* ~10.2.
- Form: `I(r) = I_e exp(-b_n [(r/r_e)^(1/n) - 1])`; at n = 0.3 it is flat with a sharp end.

**5.3 Profiles of bars in spiral galaxies**, Erwin, Debattista & Anderson 2023. https://arxiv.org/abs/2306.15739 . ABSTRACT. MIXED
- 182 bars. Classes: Peak+Shoulders, Exponential, Two-Slope, Flat-Top. Any bar with a boxy/peanut bulge is Peak+Shoulders: steep centre, then a shallow shelf, then a sharp drop. Shelf = thin outer bar.

**5.4 Structural properties of stellar bars (~300 SDSS bars)**, Gadotti 2011. https://arxiv.org/abs/1003.1719 . BODY-EXTRACT. MIXED
- Shape `(|x|/a)^c + (|y|/b)^c = 1`, c peaks at ~3 (boxy; 2 = ellipse). Mean bar Sersic n ~0.7. Semi-major axis 0.5-10 kpc, typically 3-5 kpc. Longer bars are more elliptical and boxier.

**5.5 Bar length**: 2MASS bars, 2006, https://arxiv.org/abs/astro-ph/0611540 . BODY-EXTRACT. MIXED
- Deprojected a_bar/R25: median 0.43 +/- 0.04 (Sa-Sb), 0.20 +/- 0.02 (Sc-Sd).

**5.6 Dust lanes**: On the Curvature of Dust Lanes in Galactic Bars, Comeron et al. 2009, https://www.researchgate.net/publication/229023498_On_the_Curvature_of_Dust_Lanes_in_Galactic_Bars ; On the morphology of dust lanes in galactic bars, 2015, https://arxiv.org/abs/1504.02232 . BODY-EXTRACT. MIXED (55 bars)
- Lanes run on the leading sides, offset from the major axis, joining the nuclear ring. Strong bars: straight only. Weak bars: anything from straight to curved (strength gives an *upper limit* on curvature).

**5.7 Gas inflow (Milky Way)**: Sormani & Barnes 2019, corrected in https://arxiv.org/abs/2106.08461 . SECONDHAND / ABSTRACT
- 2.7 (+1.5/-1.7) Msun/yr along the lanes; net 0.8 +/- 0.6 Msun/yr reaches the centre.
- Picture meaning (PRIOR): the bar region outside lanes and ring is swept of gas: old, smooth and yellow, nearly no H II.

---

## 6. Boxy / peanut / X bulges

**6.1 Peanuts at an Angle**, Erwin & Debattista 2013. https://arxiv.org/abs/1301.0638 . BODY-EXTRACT. MIXED
- R_box/L_bar = 0.38 +/- 0.08 (median 0.37); best-oriented subset 0.42 +/- 0.07; range 0.26-0.58.

**6.2 Box- and peanut-shaped bulges II**, Lutticke, Dettmar & Pohlen 2000. https://arxiv.org/abs/astro-ph/0008478 . ABSTRACT. MIXED?
- Bar length / box length = 2.7 +/- 0.3 (i.e. 0.37). ~45% of edge-on discs show a boxy/peanut bulge (SECONDHAND).

**6.3 Quantifying the X/peanut structure in edge-on galaxies**, Ciambur & Graham 2016. https://academic.oup.com/mnras/article/459/2/1276/2595156 . BODY-EXTRACT. MIXED?
- 12 galaxies; X height above the plane 0.1-0.5 disc scale lengths (up to ~2.6 kpc). Longer = higher = stronger.

**6.4 Milky Way X**, Ciambur, Graham & Bland-Hawthorn 2017. https://arxiv.org/abs/1706.09902 . ABSTRACT
- Radius 1.67 +/- 0.27 kpc, height 0.65 +/- 0.17 kpc (ratio 0.39: X arms ~21 deg above the plane, DERIVED).

---

## 7. Extraplanar dust and vertical structure

**7.1 HST imaging of extraplanar dust in NGC 4217**, Thompson, Howk & Savage 2004. https://ui.adsabs.harvard.edu/abs/2004AJ....128..662T/abstract . ABSTRACT. **Preferred clean source.**
- Narrow filaments, loops and clouds at z > 0.4 kpc, traced to ~2 kpc, on both sides. 12 were measured. N_H >~ 4e20 cm^-2, mass >~ 2e5 Msun each.
- DERIVED: 4e20 / 1.87e21 = A_V ~0.2 as a lower bound.

**7.2 A Search for Extraplanar Dust in Nearby Edge-On Spirals**, Howk & Savage 1999. https://arxiv.org/abs/astro-ph/9902061 . ABSTRACT/BODY-EXTRACT. MIXED (only general statements used)
- 5 of 7 suitable systems show it. An A_V "~0.8" value was truncated in the extract (may continue as a range). Individual loop: 0.8 kpc across, top at z ~1.3 kpc; another reaches 1.5 kpc. No correlation cloud by cloud with ionised gas.
- **NGC 4013 and NGC 4302**: Rueff et al. 2013, https://arxiv.org/abs/1301.0325 , BODY-EXTRACT: same picture. NGC 4013 value 2.6 and NGC 4302 <=2.3 in a companion table are probably maximum z in kpc. CHECK.

**7.3 Dust in CALIFA edge-on galaxies (radiative transfer, 12 galaxies)**, De Geyter et al. 2014. https://arxiv.org/abs/1403.7527 . SECONDHAND for the numbers. **Preferred clean source.**
- Stars: h_R = 4.23 +/- 1.23 kpc, h_z = 0.51 +/- 0.27 kpc. Dust: h_R = 6.03 +/- 2.92 kpc, h_z = 0.23 +/- 0.10 kpc. Dust/star length ratio 1.73 +/- 0.83.
- DERIVED: dust/star height ratio 0.45; star h_z/h_R = 0.12; dust h_z/h_R = 0.04.
- Rotation speed below ~120 km/s: no sharp dust lane, puffy dust instead (Dalcanton et al. 2004, SECONDHAND).
- Xilouris et al. 1999 and later Herschel edge-on samples contain two forbidden galaxies: values **not used**. The same applies to Casasola et al. 2017 (face-on, https://arxiv.org/abs/1706.05351), whose sample probably includes several.

**Not found:** measured filament widths. PRIOR: ~20-100 pc wide, 200-1000 pc long, tens to a hundred visible in a large edge-on galaxy at HST resolution.

---

## 8. Disc truncations

**8.1 Structure of galactic disks: late-type spirals with SDSS**, Pohlen & Trujillo 2006. https://arxiv.org/abs/astro-ph/0603682 . ABSTRACT/BODY-EXTRACT. MIXED (90 galaxies)
- Type I (pure exponential) ~10%; Type II (down-bending) ~60%; Type III (up-bending) ~30%.
- Type II break at 2.5 +/- 0.6 inner scale lengths (SECONDHAND, review https://arxiv.org/abs/1101.1771). Type III break at 4.9 +/- 0.6, mu_r = 24.7 +/- 0.8 mag/arcsec^2.

**8.2 Outer disks of barred early types**, Erwin, Pohlen & Beckman 2008. https://arxiv.org/abs/0709.3505 . BODY-EXTRACT. MIXED
- 35% have a break linked to the bar's outer resonance, at 2-3 bar radii (near an outer ring).

**8.3 Impact of bars on disk breaks (S4G)**, Munoz-Mateos et al. 2013. https://arxiv.org/abs/1304.6083 . ABSTRACT. MIXED
- R_break/R_bar depends on mass: ~2 in massive galaxies, up to ~10 below 10^10 Msun. S4G decomposition paper (https://arxiv.org/abs/1503.06550): inner and outer slopes differ by about a factor of 2.

**Form (PRIOR, Erwin et al. 2008):** `I(r) = S I0 exp(-r/h_in) [1 + exp(a(r - R_b))]^((1/a)(1/h_in - 1/h_out))`, with `S = [1 + exp(-a R_b)]^(-(1/a)(1/h_in - 1/h_out))`; a ~ 0.5/arcsec or a few per h.

---

## 9. Star clouds, surface-brightness fluctuations, power spectra

**9.1 SBF definition**, Tonry & Schneider 1988, summarised at https://arxiv.org/abs/astro-ph/9807124 and https://ned.ipac.caltech.edu/level5/Jacoby/Jacoby9_1.html . SECONDHAND
- Mean pixel flux = N f, variance = N f^2, so **variance / mean = flux of one "fluctuation star"**: `Lbar = sum(n_i L_i^2) / sum(n_i L_i)`.

**Renderer formula (DERIVED):**
- `mbar = Mbar + 5 log10(D/10 pc) + extinction`
- `m_pix = mu - 2.5 log10(A)`, A = area in arcsec^2
- `sigma/mean = 10^(0.2 (m_pix - mbar))`
- With a PSF, use A_eff = 4 pi s^2 (Gaussian, s = FWHM/2.355), and correlate the noise over the PSF.
- Examples: mu_i = 22, D = 10 Mpc, Mbar_i = -1.67 (g-i = 0.7). HST with 0.1" FWHM: 36% rms. Ground at 0.8": 4.5% rms. Falls as 1/D: at 20 Mpc 18% and 2.2%.
- For few stars per area (sigma/mean > ~0.3) draw Poisson stars from a luminosity function; Gaussian noise looks wrong.

**9.2 Blue calibration (i band)**: Carlsten et al. 2019, https://arxiv.org/abs/1901.07575 ; Kim & Lee 2021, https://arxiv.org/abs/2110.02522 ; coefficients as quoted in https://arxiv.org/abs/2403.16235 . SECONDHAND
- `Mbar_i = -3.17(19) + 2.15(35)(g-i)`, rms 0.26, valid 0.3 <= g-i <= 0.8.
- `Mbar_i = -2.65(13) + 1.28(24)(g-i)`, rms 0.16, valid ~0.2-0.8. At g-i = 0.5: -2.10 and -2.01 (agree).

**9.3 Red calibration (I band)**, Tonry et al. form, quoted in https://arxiv.org/abs/1403.3667 . SECONDHAND
- `Mbar_I = -1.70(7) + 4.5(25)[(V-I) - 1.15]`. (Tonry 2001 zero point -1.74: PRIOR.)

**9.4 Other bands**: only qualitative result found (https://arxiv.org/abs/2110.02522): young stars add more fluctuation in g than in i. **No table by band seen.** PRIOR for old, near-solar populations: Mbar ~ +2.3 (B), +0.9 (V), -0.1 (R), -1.5 (I), -5.6 (K). So red-band speckle is stronger in old light; blue speckle comes from young stars placed explicitly.

**9.5 Pixel CMDs in M31**, Conroy & van Dokkum 2016. https://arxiv.org/abs/1602.05580 . ABSTRACT
- HST pixels in M31 hold ~30-1000 stars; graininess still carries information to >=10^4 stars per pixel.

**9.6 Dust power spectra in the Local Group**, Koch et al. 2020. https://arxiv.org/abs/1912.09459 . ABSTRACT. **Preferred**
- `P(k) ~ k^-beta` (1D profile of the 2D spectrum): beta = 2.0-2.5 in the LMC, SMC and M31; 1.3 in M33. **No universal break**, no disc-thickness signature.

**9.7 H I**: beta ~2.7 and ~2.1 for M31/M33 (which is which not confirmed) on scales >~200 pc, quoted in https://arxiv.org/abs/2506.17387 . SECONDHAND.

**9.8 M51 power spectra (HST/JWST)**, 2025. https://arxiv.org/abs/2504.05430 . ABSTRACT/BODY-EXTRACT
- H-alpha spectrum changes slope at ~120 pc. Quoted M33 breaks: ~50 pc (UV) to ~300 pc (H-alpha). Contested: 9.6 finds none.

**9.9 Optical light in M33 (azimuthal cuts)**, Elmegreen et al. 2003. https://arxiv.org/abs/astro-ph/0305050 . BODY-EXTRACT
- Intrinsic 1D slope -0.7 +/- 0.7 in B, V, R; a Kolmogorov slope (-5/3) with foreground stars fits equally well. For isotropic fields a 1D slope of -p corresponds to 2D slope -(p+1): -5/3 -> -8/3 (DERIVED).

---

## 10. Colour profiles

**10.1 Color Profiles of Spiral Galaxies**, Bakos, Trujillo & Pohlen 2008. https://arxiv.org/abs/0807.2776 . ABSTRACT. MIXED (85 galaxies)
- Type II: U-shape, bluest g'-r' = 0.47 +/- 0.02 **at the break**, redder beyond. Type III: 0.57 +/- 0.02 near the break. The stellar mass profile has almost no break.

**10.2 Outer disks with Pan-STARRS1 (698 galaxies)**, Zheng et al. 2015. https://arxiv.org/abs/1412.3209 . ABSTRACT/BODY-EXTRACT
- Mostly distant galaxies, so practically clean. Type I outer disc flat at g-r ~0.46 (attribution to this paper or to Bakos not certain). Breaks near Petrosian r90 in blue bands. Outer discs redden.

**10.3 Colour gradients of spiral disks in SDSS (~20,000 galaxies)**, 2009. https://arxiv.org/abs/0905.4020 . ABSTRACT. Practically clean.
- Mean disc gradient g-r: -0.006 mag/kpc; r-z: -0.018 mag/kpc. `G_gr = -0.011 mu_d + 0.233` (steeper at low surface brightness).

**10.4 Colours of 86 face-on spirals**, de Jong 1996. https://www.stsci.edu/~dejong/thes/chap04.pdf . ABSTRACT; amplitudes SECONDHAND. MIXED
- Bluer outward over several scale lengths; total B-R change ~0.6 mag including the bulge; dust is not the main cause (<0.3 mag in B-R). B scale length is ~1.15x the K' one for most.

**10.5 M31**: Walterbos & Kennicutt 1987, quoted in https://arxiv.org/abs/astro-ph/0612228 . SECONDHAND
- B-R = 1.79 inner, 1.40 outer.

**10.6 Integrated colours**: https://arxiv.org/abs/astro-ph/0203220 . BODY-EXTRACT. Mean corrected B-V: Sb 0.65, Sbc 0.59.

**Working table, Type II Sb-Sc spiral.** Shape is sourced (10.1-10.4); the centre and 1 h values are PRIOR/DERIVED:

| r/h | 0 (bulge) | 0.5 | 1 | 2 | 2.5 (break) | 3-3.5 |
|---|---|---|---|---|---|---|
| g-r | 0.75 | 0.65 | 0.58 | 0.50 | **0.47** | 0.52-0.55 |
| B-V ~ 0.98(g-r)+0.22 (PRIOR) | 0.96 | 0.86 | 0.79 | 0.71 | 0.68 | 0.73-0.76 |

Those B-V values are uncorrected for inclination and Galactic dust, and come out ~0.1 redder than 10.6; for Sc-Sd shift the whole row bluer by ~0.1. **Azimuthal averages: arms are bluer, gaps redder.**

---

## 11. Making the picture

**11.1 Preparing RGB Images from CCD Data**, Lupton et al. 2004. https://arxiv.org/abs/astro-ph/0312483 . ABSTRACT/BODY-EXTRACT (first formula); the combination rule is PRIOR
- `f(x) = asinh(alpha Q (x - m)) / Q`; asinh(x) ~ x when small, ln(2x) when large.
- I = (r+g+b)/3; `R = r f(I)/I`, same for G, B. If max(R,G,B) > 1, divide all three by it. **Stretch intensity, not channels:** hue is kept and cores do not burn to white.

**11.2 Image-Processing Techniques for Presentation-Quality Images**, Rector et al. 2007. https://arxiv.org/abs/astro-ph/0412138 . ABSTRACT. Layered greyscales, each stretched and coloured *separately*, then combined.

**11.3 FITS Liberator user guide (ESA/ESO/NASA)**. https://esahubble.org/static/projects/fits_liberator/v301files/userguide.pdf . BODY-EXTRACT
- Order: subtract background -> scale by "scaled peak level" -> stretch (log, sqrt, asinh, cube root).
- JWST Early Release Observations paper (https://arxiv.org/abs/2207.13067, BODY-EXTRACT): asinh with a *high* scaled peak shows faint light and keeps bright features.
- Consequence: per-channel stretch *reduces* saturation in bright parts, so cores go cream/white, unlike 11.1. Observatory press images look like this.

**11.4 Real filter sets, ESA/Hubble** (B 435 blue, V 555 green, I 814 red, H-alpha 658 added in red/pink: channel mapping PRIOR, filter lists sourced)
- NGC 6217: 435, 625, 658, 814 nm (ACS). https://esahubble.org/images/heic0910s/
- NGC 3982: 555, 658, 814 nm, no B. https://esahubble.org/images/opo1036a/
- M66: 555, 814, H-alpha. https://sci.esa.int/web/hubble/-/46802-spiral-galaxy-messier-66

**11.5 ESO VLT/FORS1, NGC 1232**. https://www.eso.org/public/images/eso9845d/ . BODY-EXTRACT
- U 360 nm 10 min, B 420 nm 6 min, R 600 nm 2.5 min; seeing 0.7"; field 6.8 x 6.8 arcmin. A ready end-to-end test case: U/B/R mapping exaggerates blue arms.

**11.6 Sky brightness, Paranal**, Patat 2003. https://arxiv.org/abs/astro-ph/0301115 . Extracts conflict: CHECK.
- Extract: 22.1, 21.1, 20.3, 19.0 mag/arcsec^2 (B, V, R, I). My recollection of the dark-time values: U 22.3, B 22.6, V 21.6, R 20.9, I 19.7 (PRIOR; an extract fragment supports 22.3 and 22.6).

**11.7 Seeing, Paranal** (FWHM): 0.66" (ESO DIMM, https://www.ing.iac.es/astronomy/development/hap/sites.html); 0.74" (2016-2018, https://arxiv.org/abs/1912.04751); La Silla 0.87". BODY-EXTRACT. PRIOR: Maunakea ~0.6-0.7", SDSS r ~1.3". Seeing profile: Moffat, beta 3-4 (PRIOR).

**11.8 HST**: STScI handbook, https://hst-docs.stsci.edu/acsihb/chapter-2-considerations-and-changes-after-sm4/2-3-comparison-of-wfc-and-uvis . BODY-EXTRACT
- ACS/WFC 0.05"/pix, 202" field; WFC3/UVIS 0.04"/pix, 162" field. UVIS PSF FWHM 0.067" (F475W), 0.074" (F814W) (BODY-EXTRACT of a survey paper). ACS final images ~0.08-0.10" (PRIOR).
- Scale: 1" = 4.85 pc x D/Mpc. At 10 Mpc an ACS pixel is 2.4 pc; 0.8" seeing is 39 pc.

---

## 12. Dust opacity, arms and between arms

**12.1 Seeing Galaxies through Thick and Thin I**, White, Keel & Conselice 2000. https://arxiv.org/abs/astro-ph/9608113 (published: https://iopscience.iop.org/article/10.1086/317011 ). ABSTRACT
- Arms and resonance rings: can exceed A_B = 2 at almost any radius.
- Interarm: ~1 mag (B) at 0.3 R25 falling to ~0 at R25; scale length like the starlight. A body extract gives individual interarm values of 0.07-0.4.
- Grey-ish extinction from clumping: A_B/A_I ~1.6 (Galactic law ~2.2, PRIOR).

**12.2 Same, II (spectroscopy, six spirals)**, Domingue, Keel & White 2000. https://arxiv.org/abs/astro-ph/0007361 . ABSTRACT
- Face-on corrected: interarm A_B ~0.1; arms ~0.3.

**12.3 Opacity of Spiral Galaxy Disks IV**, Holwerda et al. 2005. https://www.astro.rug.nl/~vdkruit/jea3/homepage/OpacityIV.pdf . BODY-EXTRACT. MIXED (trends only)
- Opacity reaches out to R25. Arms are more opaque and fall more steeply with radius; disc between arms nearly flat. In arms opacity tracks surface brightness (VI: https://arxiv.org/abs/astro-ph/0509438).

**12.4 Extended dust disc in an occulting pair**, Holwerda et al. 2009. https://iopscience.iop.org/article/10.1088/0004-6256/137/2/3000 . SECONDHAND: spiral dust lanes seen to 1.5 R25.

**12.5 M51**: mean A_V 0.70 +/- 0.04 (https://iopscience.iop.org/article/10.1088/1674-4527/21/1/6 , BODY-EXTRACT); H II regions mean A_V 3.1; dark lane sightline E(B-V) = 1.0 vs 0.4 at the arm's inside edge; molecular arms A_V 12-18 on the CO beam (https://arxiv.org/abs/1007.0692). SECONDHAND/BODY-EXTRACT.

**12.6 Reading these together (DERIVED):** a smoothed arm has A_B 0.3-2; the lane inside it is a thin set of clumps with A_V of several. Generate clumpy dust and let averaging produce the greyness; do not paint a smooth lane.

**12.7 Lane darkness (DERIVED, mid-plane sheet, no scattering):** `I/I0 = 1 - f_b (1 - e^-tau)`, f_b = fraction of light behind = 0.5 for a thin face-on dust layer. The maximum dimming is only 0.75 mag even at infinite tau, **except** for young stars that share the dust layer. So face-on lanes saturate at about half brightness, while edge-on lanes go nearly black.

---

# LAWS TO IMPLEMENT (one page)

Status: A = abstract, B = body extract, S = secondhand, P = prior, D = derived; m = mixed sample.

| Quantity | Value and scatter | Source |
|---|---|---|
| Arm pitch | 14.8 +/- 5.3 deg; same in all bands | 2.7 Bm, 2.10 |
| Arm segments | ~5 kpc long, abrupt kinks; pitch sigma/mean 0.56 +/- 0.25 | 2.11 S, 2.7 Sm |
| Arm width | 0.14 +/- 0.05 r25, widening outward (86%) | 2.7 Am |
| Arm contrast | B 0.93, I 0.81, 3.6 um 0.99 mag, +/-0.3-0.5; rises with radius; flocculent: weaker, blue only | 2.5 Bm, 2.6 |
| Light in arms | 10-25% (M51 >=30%, UV ~60%) | 2.8 Am, 2.9 |
| Dust lane to young clusters | ~220 pc, delay 7.1 +/- 0.5 Myr; d = abs(Om - Om_p) R t sin(pitch) | 2.4 S, 2.2 S, D |
| Lopsidedness A1/A0 | mean 0.1, 30% >= 0.2, grows with R | 2.12 Am |
| Feather spacing | 300-800 pc (model 530), larger outward | 1.2 S, 1.4 B |
| Feather pitch, length | 40-80 deg (mean 50-60), 1-5 kpc | 1.2 Sm |
| Big H II complexes | on spurs | 1.5 B |
| Star complexes | ~0.6 kpc, every ~1.1 kpc on a string (M31) | 3.9 S |
| Association diameter | peak 40-80 pc (M31 ~110), no true scale | 3.2 B |
| Association luminosity | dN/dL ~ L^-2.00 +/- 0.03 | 3.1 B |
| Young-star fractal dimension D2 | 1.5 +/- 0.15 | 3.3, 3.4 B |
| Cluster correlation slope | -0.28 (M51), -0.35 (NGC 7793) | 3.5, 3.6 |
| Clustering fades | flat at ~100 Myr (SMC 75, LMC 175); small scales first | 3.5, 3.8 A |
| H II luminosity function | -1.42 below 10^37.1 erg/s, -2.25 above | 4.1 A |
| H II size | L = 10^37.1 (D/30 pc)^3.04; exponent range 2.3-3.0 | 4.1 A, D |
| H II life | blob 3 Myr, shell 4 Myr, gone 5 Myr; shell R up to ~200 pc | 4.7 A, 4.6 S |
| H II between arms | 40% of number, 14% of light (M31) | 4.4 A |
| Bar half-length | 0.43 R25 (Sa-Sb), 0.20 R25 (Sc-Sd) | 5.5 Bm |
| Bar shape | superellipse c ~3 | 5.4 Bm |
| Bar profile | Sersic n 0.3 (log M* > 10.2), 0.85 (below) | 5.2 Bm |
| Bar dust lanes | leading side; straight if strong | 5.6 B |
| Nuclear ring radius | <= 0.25 R_bar; ellipticity 0-0.4 | 5.1 Am |
| Boxy bulge / bar length | 0.38 +/- 0.08 (0.26-0.58) | 6.1 Bm |
| X height | 0.1-0.5 h_R; Milky Way height/radius 0.39 | 6.3, 6.4 |
| Dust / star scale height | 0.23 / 0.51 kpc = 0.45 | 7.3 S |
| Dust / star scale length | 1.73 +/- 0.83 | 7.3 S |
| Extraplanar filaments | z 0.4-2 kpc, N_H >= 4e20, >= 2e5 Msun; width 20-100 pc is P | 7.1 A |
| No thin lane | V_rot < 120 km/s | 7.3 S |
| Disc break mix | I 10%, II 60%, III 30% | 8.1 Am |
| Break radius | II: 2.5 +/- 0.6 h; III: 4.9 +/- 0.6 h; slopes differ ~2x | 8.1, 8.3 |
| SBF (blue discs) | Mbar_i = -3.17 + 2.15(g-i), rms 0.26 | 9.2 S |
| Pixel graininess | sigma/mean = 10^(0.2(m_pix - mbar)) | 9.1 D |
| Dust power spectrum | k^-2.0 to -2.5 (M33 -1.3), no break needed | 9.6 A |
| H-alpha spectrum | bend ~120 pc (M51; contested) | 9.8 A |
| Colour | g-r 0.47 at break, U-shaped; -0.006 mag/kpc mean; B-R falls ~0.6 in total | 10.1, 10.3, 10.4 |
| Interarm opacity | A_B ~1 at 0.3 R25 to 0 at R25; other sample ~0.1 | 12.1, 12.2 A |
| Arm opacity | A_B 0.3 to >2, clumpy; A_B/A_I ~1.6 | 12.1, 12.2 A |
| Stretch | asinh(alpha Q (x - m))/Q | 11.1 B |
| Seeing / pixels | Paranal 0.66-0.74"; ACS 0.05", UVIS 0.04"; UVIS PSF 0.067-0.074" | 11.7, 11.8 |

## Still missing
1. Feather/spur optical contrast. 2. Filament widths and numbers in edge-on galaxies. 3. SBF magnitudes in B, V, g, r as a table (only PRIOR). 4. Measured g-r or B-V at exactly 0, 1, 2, 3 scale lengths. 5. Arm contrast tabulated against radius by band. 6. ACS PSF widths and a confirmed Paranal sky table. 7. Star-complex size against galaxy size. 8. Clean re-computation of every MIXED sample without the forbidden galaxies (needs the papers' tables).
