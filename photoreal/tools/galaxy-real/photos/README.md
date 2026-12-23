# Galaxy photographs: NOT YET COLLECTED

**Status: no photograph has been downloaded, opened or measured. There is no yardstick here yet.** esahubble.org, eso.org, noirlab.edu, legacysurvey.org, SDSS, Wikimedia, CDS, STScI and NASA images are all refused by this environment's network settings. A request to allow six hosts was refused because nobody was present to approve it.

No measures.json and no verbal descriptions exist, on purpose: both have to come from looking at photographs. Do not give judges a description written from memory as if it were observed.

## To finish

1. A person allows these hosts in the environment settings: esahubble.org, cdn.esahubble.org, www.eso.org, cdn.eso.org, noirlab.edu, www.legacysurvey.org.
2. `python3 -I scripts/download.py img` (checks position, reads page text first, holds any page naming a banned object or survey; never run against the live hosts, image URL patterns are from memory).
3. Read pixel scale, filters, colours and processing from the saved pages; set centre, inclination and PA per picture; run `scripts/measure.py`; look at crops and write the descriptions.

## Candidates and position check

RA/Dec are J2000 degrees **from memory**, not from the pages; separations are computed from them. Rule: more than 1 degree from all 16 banned galaxies. 'Known' holds only what web search summaries of the page reported; blank means not known. Filter-to-colour mapping, exposure (except NGC 1232), pixel scale and processing remain unread for all.

| Galaxy | Kind (from memory) | RA | Dec | Nearest banned | Sep deg | Pass | Link | Known |
|---|---|---|---|---|---|---|---|---|
| M51 | grand design Sbc | 202.47 | 47.2 | NGC5055 | 5.74 | yes | https://esahubble.org/images/heic0506a/ | FoV 9.56x6.64 arcmin; ACS B435 V555 Ha658 I814 |
| NGC2841 | flocculent Sb, tilted | 140.51 | 50.98 | NGC3031 | 18.53 | yes | https://esahubble.org/images/heic1104a/ | FoV 2.58x2.02 arcmin; WFC3 U336 V547 Ha657 I814 |
| NGC4414 | flocculent Sc, tilted | 186.61 | 31.22 | NGC4676 | 4.25 | yes | https://esahubble.org/images/opo9925a/ | WFPC2, 3 filters; 60 Mly (51 Mly on potw2444a) |
| NGC5866 | edge-on S0 | 226.62 | 55.76 | NGC5907 | 1.43 | yes | https://esahubble.org/images/opo0624b/ | ACS blue/green/red; 44 Mly |
| NGC4526 | S0, tilted, dust disc | 188.51 | 7.7 | NGC4321 | 8.56 | yes | https://esahubble.org/images/potw1442a/ | FoV 2.60x2.26 arcmin; 3120x2715 px; WFPC2 |
| NGC1672 | barred SBb | 71.43 | -59.25 | NGC1300 | 42.76 | yes | https://esahubble.org/images/heic0706a/ | FoV 4.42x3.17 arcmin |
| UGC12158 | barred SBb | 340.55 | 19.99 | NGC628 | 41.61 | yes | https://esahubble.org/images/potw1035a/ | FoV 2.33x2.00 arcmin |
| NGC2525 | barred SBc | 121.41 | -11.43 | NGC3351 | 45.61 | yes | https://esahubble.org/images/heic2018b/ | FoV 2.42x2.59 arcmin |
| NGC3370 | unbarred Sc | 161.77 | 17.27 | NGC3351 | 5.62 | yes | https://esahubble.org/images/opo0324b/ | ACS; 90 Mly |
| NGC1309 | Sbc face-on | 50.53 | -15.4 | NGC1300 | 4.05 | yes | https://esahubble.org/images/opo0607a/ | 100 Mly |
| NGC5584 | Scd | 215.6 | -0.39 | NGC4594 | 27.79 | yes | https://esahubble.org/images/potw1112a/ | 70 Mly |
| NGC3344 | Sbc weak bar | 160.88 | 24.92 | NGC3351 | 13.22 | yes | https://esahubble.org/images/heic1803a/ | 20 Mly; id inferred from news page heic1803 |
| NGC634 | Sa tilted | 24.58 | 35.36 | NGC891 | 11.08 | yes | https://esahubble.org/images/potw1122a/ | ACS; 250 Mly |
| NGC1566 | grand design Sbc | 65.0 | -54.94 | NGC1300 | 37.33 | yes | https://esahubble.org/images/potw1422a/ | 2014 release (chosen because older than PHANGS) |
| NGC4302 | edge-on Sc (with NGC4298) | 185.43 | 14.6 | NGC4321 | 1.25 | yes | https://esahubble.org/images/heic1709a/ | mosaic, Jan 2017 |
| NGC4565 | edge-on Sb | 189.09 | 25.99 | NGC4676 | 5.21 | yes | https://esahubble.org/images/potw1228a/ | 40 Mly |
| NGC4631 | edge-on Sd | 190.53 | 32.54 | NGC4676 | 2.00 | yes | https://esahubble.org/images/potw1146a/ | 19 Mly |
| M106 | tilted Sbc | 184.74 | 47.3 | NGC4736 | 8.41 | yes | https://esahubble.org/images/heic1302a/ | Hubble + amateur data mix; >20 Mly |
| NGC1132 | giant elliptical | 43.22 | -1.27 | NGC1300 | 19.29 | yes | https://esahubble.org/images/heic0804a/ | 300 Mly (320 in release text) |
| NGC3923 | shell elliptical | 177.76 | -28.81 | NGC4594 | 20.64 | yes | https://esahubble.org/images/potw1519a/ | 90 Mly |
| NGC1316 | dusty early type | 50.67 | -37.21 | NGC1300 | 17.81 | yes | https://esahubble.org/images/opo0511a/ |  |
| M87 | giant elliptical | 187.71 | 12.39 | NGC4321 | 3.93 | yes | https://esahubble.org/images/opo1018a/ | 55 Mly; page is a multi-image panel, needs care |
| NGC1232 | face-on Sc | 47.44 | -20.58 | NGC1300 | 2.61 | yes | https://www.eso.org/public/images/eso9845d/ | VLT FORS1 U360 10min, B420 6min, R600 2.5min; 60 Mly |
| NGC1365 | barred SBb | 53.4 | -36.14 | NGC1300 | 17.01 | yes | https://www.eso.org/public/images/eso9920f/ | VLT FORS1 B V R; about 7x7 arcmin; id-to-FORS1 match unconfirmed |
| NGC1097 | barred SBb | 41.58 | -30.27 | NGC1300 | 13.23 | yes | https://www.eso.org/public/images/eso0438d/ | VLT VIMOS B V R, Dec 2004 |
| NGC1398 | barred ringed SBab | 54.72 | -26.34 | NGC1300 | 8.22 | yes | https://www.eso.org/public/images/potw1801a/ | VLT FORS2; 65 Mly |
| NGC6744 | face-on Sbc | 287.44 | -63.86 | NGC5236 | 60.50 | yes | https://www.eso.org/public/images/eso1118a/ | MPG/ESO 2.2m WFI; 30 Mly |
| NGC253 | tilted Sc | 11.89 | -25.29 | NGC1300 | 35.54 | yes | https://www.eso.org/public/images/eso0902a/ | MPG/ESO 2.2m WFI, four filters |
| NGC4945 | near edge-on | 196.36 | -49.47 | NGC5236 | 20.49 | yes | https://www.eso.org/public/images/eso9922a/ | MPG/ESO 2.2m WFI, 1999 |
| M33 | flocculent Scd | 23.46 | 30.66 | NGC628 | 14.89 | yes | https://noirlab.edu/public/images/noao-m33lgs_ubvIha/ | Mayall 4m Mosaic, U B V I Ha |
| NGC6946 | face-on Scd | 308.72 | 60.15 | NGC5907 | 39.56 | yes | https://noirlab.edu/public/images/noao-ngc6946kpno/ | Mayall 4m Mosaic, U B V I Ha, 2008 |
| NGC7331 | tilted Sb | 339.27 | 34.42 | NGC891 | 44.08 | yes | https://noirlab.edu/public/images/noao-02325/ | Mayall 4m, 1975 exposure |
| M31 | tilted Sb | 10.68 | 41.27 | NGC891 | 18.57 | yes | https://noirlab.edu/public/images/noao-m31lgs_ubvIha/ | Mayall 4m Mosaic, U B V I Ha; about 600 Mpx: only smallest size |
| NGC3521 | flocculent Sbc | 166.45 | -0.04 | NGC3351 | 12.93 | yes | https://www.legacysurvey.org/viewer/jpeg-cutout?ra=166.45&dec=-0.04&layer=ls-dr9&pixscale=0.4&size=1600 | 0.4 arcsec/px by request; sky coverage unchecked |
| NGC3628 | edge-on Sb pec | 170.07 | 13.59 | NGC3351 | 9.06 | yes | https://www.legacysurvey.org/viewer/jpeg-cutout?ra=170.07&dec=13.59&layer=ls-dr9&pixscale=0.5&size=1600 | 0.5 arcsec/px by request; sky coverage unchecked |
| NGC1055 | edge-on Sb | 40.44 | 0.44 | NGC1300 | 21.92 | yes | https://www.legacysurvey.org/viewer/jpeg-cutout?ra=40.44&dec=0.44&layer=ls-dr9&pixscale=0.4&size=1600 | 0.4 arcsec/px by request; sky coverage unchecked |
| NGC3190 | near edge-on Sa | 154.52 | 21.83 | NGC3351 | 11.87 | yes | https://www.legacysurvey.org/viewer/jpeg-cutout?ra=154.52&dec=21.83&layer=ls-dr9&pixscale=0.262&size=1600 | 0.262 arcsec/px by request; sky coverage unchecked |
| NGC4565 | edge-on Sb | 189.09 | 25.99 | NGC4676 | 5.21 | yes | https://www.legacysurvey.org/viewer/jpeg-cutout?ra=189.09&dec=25.99&layer=ls-dr9&pixscale=0.6&size=1600 | 0.6 arcsec/px by request; sky coverage unchecked |
| M87 | giant elliptical | 187.71 | 12.39 | NGC4321 | 3.93 | yes | https://www.legacysurvey.org/viewer/jpeg-cutout?ra=187.71&dec=12.39&layer=ls-dr9&pixscale=0.4&size=1600 | 0.4 arcsec/px by request; sky coverage unchecked |
| NGC1387 | S0 | 54.24 | -35.51 | NGC1300 | 16.54 | yes | https://www.legacysurvey.org/viewer/jpeg-cutout?ra=54.24&dec=-35.51&layer=ls-dr9&pixscale=0.262&size=1600 | 0.262 arcsec/px by request; sky coverage unchecked |

Not included: NGC 4298 shares the NGC 4302 frame. NGC 1566 and NGC 1672 use older releases rather than the newer ones, which may be PHANGS data. NGC 2217, NGC 6814 and NGC 2997 (only infrared or single-band found) have no suitable link yet.

## Measuring code

`scripts/measure.py`: `measure(linear_rgb, pc_per_px, (x0,y0), inclination, pa, kind, bar_pa)`. PA is counter-clockwise from image up. Definitions are in the docstrings. `scripts/test_measure.py` checks it on synthetic input with known answers; it has never been run on a photograph. Limits: the lane FWHM reads about 20% narrow (97 for a true 120 pc) because the flanks clip the dip; the band label s peaks for a sine of period about 2s; knot sizes include about 0.8 px of smoothing.
