"""Published measurements. No paper could be opened (network policy); all values were read in web-search extracts on 24 Dec 2026
and are tagged SEARCH. OGLE-IV: Mroz and others 2019, ApJS 244, 29 (arXiv:1906.02210), table 7: sources I < 21, t_E < 300 d.
name: l, b, tau, err (1e-6), Gamma, err (1e-6 / star / yr), Gamma per deg^2 per yr, err, mean t_E, err (days); None = not seen."""
OGLE = dict(
    BLG500=(.9999, -1.0293, 1.93, .21, 23.9, 2.0, None, None, None, None), BLG501=(-.0608, -1.64, 2.13, .15, 24.1, 1.4, None, None, 20.5, 1.1),
    BLG502=(-3.2832, -3.4735, 1.22, .12, 11.0, .9, None, None, None, None), BLG503=(-4.3547, -4.0831, .74, .10, 5.5, .7, None, None, 31.4, 3.3),
    BLG504=(2.1491, -1.7747, 1.45, .12, 16.9, 1.2, None, None, 20.0, 1.2), BLG505=(1.087, -2.389, 2.09, .17, 22.2, 1.1, None, None, 21.8, 1.5),
    BLG506=(.0103, -2.9974, 1.97, .25, 16.5, 1.1, None, None, 28.0, 2.9), BLG511=(3.2835, -2.5219, 1.43, .15, 13.5, 1.0, 113.9, 8.1, 24.5, 2.0),
    BLG512=(2.2154, -3.1355, 1.44, .13, 14.0, .9, 148.5, 9.0, 24.0, 1.5), BLG513=(1.1399, -3.7432, .89, .08, 8.5, .7, 76.0, 5.4, 24.4, 1.6),
    BLG520=(2.2603, -4.4933, .71, .09, 5.6, .5, None, None, 29.5, 2.6), BLG525=(2.2975, -5.8574, .40, .08, 3.2, .5, None, None, 29.9, 3.4),
    BLG526=(1.226, -6.4752, .31, .08, 2.3, .5, 7.8, 1.8, 31.3, 4.9), BLG527=(8.8082, -3.6426, .92, .15, 5.5, .9, 21.9, 3.5, 39.5, 5.0),
    BLG534=(-1.1356, -2.2547, 1.55, .15, 17.2, 1.3, 104.8, 8.1, 20.8, 1.6), BLG535=(-2.2129, -2.8632, 1.67, .15, 15.2, 1.1, 85.2, 6.4, 25.7, 1.7),
    BLG536=(-5.3552, -6.049, .51, .14, 3.8, 1.1, 12.2, 3.4, 31.3, 6.0), BLG539=(-4.2223, -6.8055, .61, .21, 4.0, 1.4, 11.6, 4.0, 34.9, 11.9),
    BLG605=(-6.585, -3.9567, .77, .17, 3.9, .8, 14.7, 3.0, 45.9, 8.5), BLG606=(-7.6615, -4.5597, .98, .50, 3.8, 1.2, 10.3, 3.2, 60.3, 24.7),
    BLG633=(3.6341, 2.1945, 1.72, .20, 13.1, 1.4, 52.4, 5.4, 30.4, 2.8))
# The first job judged its model on these four, and the fault that led to the mend was seen in them. All others are tests kept apart.
SEEN_BEFORE = ('BLG501', 'BLG504', 'BLG505', 'BLG525')
# Fits against distance from the plane: value at 3 deg (1e-6), slope per degree: x = a exp(c (3 - |b|)). SEARCH.
FITS = {'OGLE-IV tau, b>0': (1.32, .06, .35, .08), 'OGLE-IV Gamma': (13.4, .3, .49, .02), 'MOA-II 9 yr tau': (1.75, .04, .34, .02), 'MOA-II 9 yr Gamma': (16.08, .28, .44, .02), 'EROS-2 tau, giants': (1.62, .23, .43, .16)}
