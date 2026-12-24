# Journeys on true transfer orbits: sources and findings

Research of 2026-12-24. Facts and numbers only; no code was copied.

**Labels.** READ = the file or page was opened, and the relevant parts were read (long manuals and source files not end to end).
ABSTRACT = only the abstract or a summary was seen in search results. SECONDHAND = numbers come from a search result, page not opened.
PRIOR = from memory. COMPUTED = our own arithmetic.

**Limit of this research.** The session's network let us open GitHub only. arXiv, NASA, NTRS, Wikipedia, the KSP wiki and forums were blocked.
So 27 sources were opened, all on GitHub (open-source flight tools, game mods, manuals), and the papers, films and player reviews are ABSTRACT or SECONDHAND.
Check a SECONDHAND number at its page before it becomes a hard limit in code.

## 1. Published cases for tests

Units km, s, km/s unless said. "Check" = we propagated (r1, v1) for the time of flight with our own two-body propagator (universal variables) and compared with r2: relative miss.
mu Earth = 398600.4418 unless said.

### 1.1 Lambert, less than one turn

| # | Case | r1 | r2 | Time | v1 | v2 | Check |
|---|---|---|---|---|---|---|---|
| L1 | Vallado ex. 7-5 (lamberthub) | 15945.34, 0, 0 | 12214.83899, 10249.46731, 0 | 4560 (76 min) | 2.058913, 2.915965, 0 | -3.451565, 0.910315, 0 | 2e-7 |
| L2 | Curtis ex. 5.2, mu 398600 | 5000, 10000, 2100 | -14600, 2500, 7000 | 3600 | -5.9925, 1.9254, 3.2456 | -3.3125, -4.1966, -0.38529 | 9e-6 |
| L3 | Curtis ex. 5.3, mu 398600 | 273378, 0, 0 | 145820, 12758, 0 | 48600 (13.5 h) | -2.4356, 0.26741, 0 | not given (COMPUTED -2.9108, 0.2467, 0) | 2e-5 |
| L4 | Battin ex. 7.12, mu 39.47692641 AU^3/yr^2, AU and years | 0.159321004, 0.579266185, 0.052359607 | 0.057594337, 0.605750797, 0.068345246 | 0.010794065 | -9.303603251, 3.018641330, 1.536362143 | not given | 4e-7 |
| L5 | Der I, prograde | 2249.171260, 1898.007100, 5639.599193 | 1744.495443, -4601.556054, 4043.864391 | 1618.50 | -2.09572809, 3.92602196, -4.94516810 | 2.46309613, 0.84490197, 6.10890863 | 6e-9 |
| L6 | Der I, retrograde | same | same | same | 1.94312182, -4.35300015, 4.54630439 | -2.38885563, -1.42519647, -5.95772225 | 2e-9 |
| L7 | poliastro issue 840, retrograde | 10000, 0, 0 | 8000, -5000, 0 | 7200 | 0.36591277, 5.8228806, 0 | 3.99397599, 4.78236576, 0 | 9e-7 |
| L8 | GMAT hyperbola, retrograde | 7100, 200, 1300 | -47332.7499, -54840.2027, -37100.17067 | 12000 | 0, -10.35, -5.5 | -4.3016, -3.4314, -2.5467 | 8e-10 |
| L9 | GMAT hyperbola, prograde (loose) | 7100, 200, 1300 | -38113.5870, 67274.1946, 29309.5799 | 12000 | 0, 10.35, 5.5 | -3.6379, 4.4932, 1.7735 | **7e-4**: use a loose limit or skip |
| L10 | Mengali-Quarta ex. 6.1 (Tudat). Unit c = 6378.136 | 2c, 0, 0 | 2c, 2*sqrt(3)*c, 0 | 4033.9 (5 x 806.78) | 2.7358, 6.5943, 0 | -1.3679, 4.22503, 0 | 5e-7 |
| L11 | Noomen hyperbola (Tudat). AU = 149597870.7 | 0.02 AU, 0, 0 | 0, -0.03 AU, 0 | 100 days | -0.745457, 0.156743, 0 | 0.104495, -0.693209, 0 | 1e-6 |

L2 differs from L1 in mu on purpose: the book uses 398600.
poliastro prints L1 with slightly different digits (r2 x = 12214.83399, v1 = 2.058925, 2.915956). Use the lamberthub row: it closes to 2e-7.

Sun-centred (metres and m/s in the source, given here in km, km/s), mu 1.32712428e11:

- **L12 Earth-Mars, retrograde, 300 days.** r1 = -131798187.44390, -72114797.01941, 2343.78239; r2 = 202564770.72393, -42405023.05502, -5861543.78441.
  v1 = -14.1578507230, 28.7512666558, 1.3954603763; v2 = -6.6099162674, -22.3635220240, -0.7165197146. Check: v2 agrees to 2e-10 km/s.
- **L13 nearly 180 degrees** (1 AU to 1.5 AU, transfer angle 179.999 deg, 300 days): v1 = 3.16036638, 32.62747715, 0; v2 = 3.15989184, -21.75170658, 0. Check 6e-10.

### 1.2 Lambert, several turns

**M-A, Der 2011 example 1.** r1 = 22592.145603, -1599.915239, -19783.950506; r2 = 1922.067697, 4054.157051, -8925.727465; 36000 s.

| Turns, direction, branch | v1 | v2 |
|---|---|---|
| 0, prograde | 2.000652697, 0.387688615, -2.666947760 | -3.79246619, -1.77707641, 6.856814395 |
| 0, retrograde | 2.96616042, -1.27577231, -0.75545632 | 5.8437455, -0.20047673, -5.48615883 |
| 1, prograde, high path | 0.50335770, 0.61869408, -1.57176904 | -4.18334626, -1.13262727, 6.13307091 |
| 1, prograde, low path | -2.45759553, 1.16945801, 0.43161258 | -5.53841370, 0.01822220, 5.49641054 |
| 1, retrograde, high path | 1.33645655, -0.94654565, 0.30211211 | 4.93628678, 0.39863416, -5.61593092 |
| 1, retrograde, low path | -1.38861608, -0.47836611, 2.21280154 | 3.92901545, 1.50871943, -6.52926969 |

With 18000 s and 1 turn there is **no solution**: the solver must say so. All six rows close to 6e-8 or better.

**M-B, Der 2011 example 2, hard (points almost in line).** r1 = 7231.58074563487, 218.02523761425, 11.79251215952; r2 = 7357.06485698842, 253.55724281562, 38.81222241557; 12300 s, prograde.

| Turns, branch | v1 | v2 |
|---|---|---|
| 0 | 8.79257809, 0.27867677, 0.02581527 | -8.68383320, -0.28592643, -0.03453010 |
| 1 high | 7.63353091, 0.24582764, 0.02569470 | -7.50840227, -0.24335652, -0.02658981 |
| 1 low | 8.19519089, 2.30595215, 1.75229388 | 8.07984345, 2.30222567, 1.75189559 |
| 2 high | 6.51890385, 0.21496104, 0.02618989 | -6.37230007, -0.20150975, -0.01832295 |
| 2 low | 7.00660748, 1.96687296, 1.49423471 | 6.87133644, 1.96250281, 1.49376762 |

**M-C, Tudat against PyKEP.** r1 = 4949.101422118526, 859.40244303969538, -151.53583799466802; r2 = 3648.3499884584765, 4281.8793154454567, -755.01085145052616; 10307.431655832210 s. Solutions exist for up to 4 turns.

| Turns, branch | v1 | v2 | half axis a |
|---|---|---|---|
| 0 | 10.096683163, 4.333904046, -0.764184215 | -8.110756375, -6.018464107, 1.061217604 | 10679.740 |
| 1 left | 8.918251116, 4.409344079, -0.777486328 | -7.506619690, -4.929492889, 0.869202598 | 6750.133 |
| 1 right | -1.265926485, 10.660067182, -1.879657460 | -5.584601938, 8.204558920, -1.446685102 | 10000.000 |
| 4 left | 4.812362733, 5.280020305, -0.931010038 | -5.759846247, -0.731115930, 0.128915464 | 3734.713 |
| 4 right | 1.618081785, 7.225376030, -1.274028740 | -5.148051087, 3.378294823, -0.595684526 | 3900.759 |

(2 and 3 turns are in the same file.) The rows shown close to 2e-10 or better.

**Self-made tests.** MechJeb and satkit do not rely on book cases alone: they make random orbits (MechJeb 250 seeds), propagate, solve back, and compare (1e-6). MechJeb skips pairs whose directions are within about 0.4 deg of a line (|cos| > 0.99998) and loosens the limit beyond |cos| > 0.999.

### 1.3 Hohmann, low orbit to stationary orbit (COMPUTED, r2 = 42164)

| r1 | mu | burn 1 | burn 2 | sum | time |
|---|---|---|---|---|---|
| 6678 (300 km) | 398600 | 2.42577 | 1.46684 | 3.89261 | 5.2750 h |
| 6563 (185 km) | 398600 | 2.45900 | 1.47886 | 3.93787 | 5.2564 h |
| 6778 (400 km) | 398600.4418 | 2.39751 | 1.45650 | 3.85401 | 5.2912 h |

Wikipedia gives 2.42 and 1.46 (SECONDHAND), which agrees. A calculator page gives 2.457 + 1.478 for 6778 km; that is wrong for that radius, do not use it.

### 1.4 Leaving and arriving (patched conics)

| Case | Input | Burn |
|---|---|---|
| Earth to Mars escape (Wakker table 18.2, in Tudat) | mu 398600, circular r = 6563, v-infinity 2.94461246668719 | 3.61464460281887 |
| Mars capture (same) | mu 42830, circular r = 1.1 x 3389.5, v-infinity 2.64883359973278 | 2.0871062716740798 |
| Escape from an ellipse (same) | mu 398600, a = 7378, e = 0.108430468961778, same v-infinity as row 1 | 3.2002178506657729 |

We recomputed the first two to 12 digits. Form: burn = sqrt(v_inf^2 + 2 mu/r) - speed in the parking orbit at r.

### 1.5 Curtis example 8.8, Earth to Mars (PRIOR, then checked)

Leave 1996-11-07 0h UT, arrive 1997-09-12 0h UT, 309 days, mu Sun 1.327124e11.
r1 = 1.04994e8, 1.04655e8, 988.331; r2 = -2.08329e7, -2.18404e8, -4.06287e6.
Transfer v1 = -24.4282, 21.7819, 0.948049; v2 = 22.1581, -0.19666, -0.457847.
Earth's velocity = -21.515, 20.9865, 0.000132284; Mars' velocity = 25.0386, -0.220288, -0.620623.
**v-infinity 3.1651 at departure, 2.8852 at arrival.** The digits are from memory, but the arc closes to 5e-6 and both v-infinity values follow, so they are safe as a test. The dates and 309 days are also confirmed by a student report (SECONDHAND).

### 1.6 Flybys

- **Venus flyby, set-up of Curtis ex. 8.6** (set-up seen in a University of Rome exercise, SECONDHAND; results COMPUTED). Leaves Earth's orbit (149.6e6 km) at right angles to the Sun line, meets Venus' orbit (108.2e6 km) at true anomaly -30 deg, passes at 300 km. mu Sun 1.327124e11, mu Venus 324900, Venus radius 6052, circular orbits.
  Transfer e = 0.170158, h = 4.05900e9; speed before 37.6169; v-infinity 3.73457; hyperbola e = 1.27267; **turn 103.580 deg**; aim distance 18338.
  After the flyby: **31.7823** (radial 1.769 inward) if turned one way, **37.2681** (radial 3.075 outward) the other way. We believe the first is the book's dark-side approach. v-infinity must be the same before and after.
- **Powered Venus flyby, first flyby of the ideal Cassini-1 path** (GTOP data base, in Tudat). m/s: Venus 32851.224953746, -11618.7310059974, -2055.04615890989; in 34216.4827530912, -15170.1440677825, 395.792122152361; out 37954.2431376052, -14093.0467234774, -5753.53728279429; mu 3.24860e14 m^3/s^2; lowest radius 6351800 m. **Burn needed 1090.64622870007 m/s.**
- **Free flyby exists** (Tudat): Venus 35000, 0, 0; in 36000, 0, 0; out 35000, 1000, 0 m/s; same mu and lowest radius: burn 0. For out = 34500, 0, 0 the burn is 183.8481861944 m/s.
- **Galileo** (JPL and NASA pages, SECONDHAND): Venus, Feb 1990, 16000 km, +2.2 km/s; Earth, 8 Dec 1990, 960 km, about +5.2 km/s (11,600 mph); Earth, 8 Dec 1992, 303 km, about +3.7 km/s (8,300 mph).
- **Voyager 2** (SECONDHAND): Jupiter 9 July 1979; sources differ on the distance (645,000 km NASA, 570,000 km Wikipedia; likely cloud tops against centre). About +10 km/s per flyby, rounded (Planetary Society). **Pioneer 10** at Jupiter: 9.8 to 22.4 km/s (American Journal of Physics 2003).

### 1.7 Apollo

| Event | Numbers | Label |
|---|---|---|
| Apollo 11, burn to the Moon | 10,441 ft/s = 3.182 km/s in 347.3 s, start 002:44:16 | SECONDHAND, Apollo Flight Journal and MSC note |
| Capture burn 1 | 2917.5 ft/s = 0.889 km/s in 357.53 s, 075:49:50.37 to 075:55:47.90, orbit after 169.7 x 60.0 nautical miles (314 x 111 km) | SECONDHAND, NASA SP-4029 table |
| Capture burn 2 | 159.2 ft/s = 48.5 m/s in 17 s (plan) | SECONDHAND, Flight Journal |
| Coast | 73.0 h between the two burns | COMPUTED from the times above |
| TransX tutorial, Earth orbit to Moon | about 3.14 km/s prograde | READ, Orbiter manual |

## 2. Transfer orbits and Lambert solvers

| Source | Label | What we take |
|---|---|---|
| Izzo 2015 (arXiv 2014), Revisiting Lambert's problem, https://arxiv.org/abs/1403.2705 | ABSTRACT | One unknown x, good first guess, Householder steps. Two steps on average for less than one turn. As accurate as Gooding with less work. |
| satkit guide, Lambert's problem, https://github.com/ssmichael1/satkit/blob/main/docs/guide/lambert.md | READ | Clear list of the Izzo equations. x < 1 ellipse, x > 1 hyperbola; near x = 1 use Battin's series. 2 to 3 steps. For each M >= 1 up to two solutions if the time exceeds a minimum. At 180 deg the plane is free: choose it yourself. |
| satkit solver tests, https://github.com/ssmichael1/satkit/blob/main/src/lambert.rs | READ | Notes of past faults worth testing: a wrong sign in the hyperbola branch missed r2 by 500 km at 100 s; the series near the parabola was off by up to 100%; transfer angles beyond 180 deg went the wrong way; r1 = r2 gave NaN. |
| de la Torre Sangra and Fantino 2021, Review of Lambert's problem, https://arxiv.org/abs/2104.05283 | ABSTRACT | Bate's universal variables are fastest; Izzo with Householder has the best mix of speed, robustness and accuracy. |
| 2025 paper in the same journal, https://link.springer.com/article/10.1007/s10569-025-10251-5 | ABSTRACT | Counter-view: Izzo is the simplest to write, but less robust than Gooding. So test the hard cases (M-B, L13). |
| Gooding 1990, A procedure for the solution of Lambert's orbital boundary-value problem | PRIOR | Halley steps on the Lancaster-Blanchard form, about 3 fixed steps. Our fallback. |
| Lancaster and Blanchard 1969 (NASA TN D-5368); Bate, Mueller, White 1971; Vallado 2013 ch. 7 | PRIOR | One form for ellipse, parabola and hyperbola; universal variables with bisection are slow but safe. |
| lamberthub tests, https://github.com/jorgepiloto/lamberthub | READ | Rows L1, L2, L4 to L6, L8, L9, M-A, M-B. It wrongly calls the Vallado case "example 5.7". It keeps a list of solvers that are not robust. |
| poliastro tests, https://github.com/poliastro/poliastro/blob/main/tests/test_iod.py | READ | L1 to L3, L7, M-A. Rejects points in line and impossible turn numbers with a clear error. |
| Tudat tests (Izzo; several turns), https://github.com/tudat-team/tudat/tree/master/tests/src/astro/mission_segments | READ | L10 to L13, M-C. |
| Tudat flyby and escape tests, same folder | READ | Sections 1.4 and 1.6. |
| MechJeb Gooding tests, https://github.com/MuMech/MechJeb2/blob/master/MechJebLibTest/LambertTests/GoodingTests.cs | READ | Random round-trip tests (section 1.2). |
| Apollo 11 guidance computer, conic routines, https://github.com/chrislgarry/Apollo-11/blob/master/Luminary099/CONIC_SUBROUTINES.agc | READ | Lambert ran aboard in 1969: 0.205 s per step, 20 steps enough for all problems. It loses accuracy as the angle nears 0 or 360 deg. Reusing the last answer as the first guess saves steps: good for our live preview. |

## 3. Patched conics

| Source | Label | What we take |
|---|---|---|
| Orbiter user manual, chapter on orbits, https://github.com/mschweiger/orbiter/tree/main/Doc | READ | Sphere of influence r = a (m/M)^(2/5). Position and velocity must be continuous at the border. The method is weakest there; good as a first estimate. |
| Radii from that formula | COMPUTED | Venus 616,000; Earth 925,000; Moon 66,200; Mars 577,000; Jupiter 48.2 million km. Moons sit inside the planet's sphere. |
| Principia, guide to the Mun, https://github.com/mockingbirdnest/Principia/wiki | READ | A rare number for the error: the same Mun transfer costs about 1144 m/s with full gravity and about 1113 m/s with patched conics (**3% too cheap**). Patched conics predicted a slightly raised return orbit where the ship really escapes. A slow capture transfer (1031 m/s, 2 d 16 h) cannot be found at all with patched conics. |
| Tudat full-propagation tests, https://github.com/tudat-team/tudat/blob/master/tests/src/astro/propagators/unitTestFullPropagationPatchedConicsTrajectory.cpp | READ | With the same simple forces, integrated and conic legs must agree to 1 m and 1e-6 m/s. A good test for our own evaluation. |
| NASA 1972 report, https://ntrs.nasa.gov/api/citations/19720026128/downloads/19720026128.pdf | ABSTRACT | Compares patched and integrated Earth-Moon paths for lowest heights of 59 to 4551 nautical miles. Its error tables were not reachable: **gap**. |
| Reppert 2006, https://hanspeterschaub.info/Papers/UnderGradStudents/ConicReport.pdf | ABSTRACT | Section 4.2 compares Hohmann, patched and four-body burns for Earth to Mars. Numbers not reachable: **gap**. |
| Sphere of influence of the Earth, 2022, https://arxiv.org/abs/2205.09340 | ABSTRACT | The classical radius is one of several definitions and not always the best border for patching. |

For our worlds: planets move on fixed ellipses, so patched conics is not an error against our own truth, only against nature. The visible risk is the kink at the border, not the kilometres.

## 4. Air braking and landing

| Source | Label | What we take |
|---|---|---|
| Allen and Eggers 1953 (NACA), https://ntrs.nasa.gov/citations/20050019430 | ABSTRACT | Peak braking does not depend on mass, size or drag, only on entry speed and angle, if it happens above the ground. |
| Same, closed form | PRIOR | v = v_e exp(-K rho). Peak a = v_e^2 sin(angle) / (2 e H), at v = 0.607 v_e. H is the scale height. Steep, unlifted entry only. |
| Putnam and Braun 2014, https://ssdl1.gatech.edu/sites/default/files/ssdl-files/papers/conferencePapers/AIAA-2014-2381.pdf | ABSTRACT | Peak braking and heating lie in a narrow height band, so one scale height is enough. |
| King-Hele theory: Frey 2019, https://arxiv.org/abs/1905.07972 | ABSTRACT | Loss of a and e per pass in closed form, from drag near the lowest point with density falling as exp(-h/H). One fixed H gives large errors on long ellipses; layers fix that. |
| Per pass, leading term | PRIOR | Drag loss per pass grows as rho_p sqrt(H); the lowest point stays nearly fixed while the far point sinks. |
| Mars Reconnaissance Orbiter, https://www.jpl.nasa.gov/news/nasa-mars-reconnaissance-orbiter-reaches-planned-flight-path/ | SECONDHAND | 426 passes, April to 30 August 2006; period from 35 h to 2 h. Shown as a time lapse this is a beautiful spiral of rings. |
| Aerocapture missions, https://arxiv.org/abs/2308.10384 and https://arxiv.org/abs/2306.10412 | SECONDHAND | Single-pass capture. Entry window is narrow: 1.09 deg at Mars, 1.89 deg at Titan. Small burn after it: 30 m/s Venus, 33 Mars, about 150 Titan. |
| Klumpp 1971, Apollo lunar-descent guidance, https://www.nasa.gov/wp-content/uploads/static/history/alsj/ApolloDescentGuidnce.pdf | SECONDHAND | From 15 km height to touchdown: 11 min, 17 deg around the Moon. Approach phase typically 146 s; final vertical phase from about 30 m. |
| Apollo 11 code, landing equations, https://github.com/chrislgarry/Apollo-11/blob/master/Luminary099/LUNAR_LANDING_GUIDANCE_EQUATIONS.agc | READ | Phases: ignition, braking, approach, vertical. Published form in the code's notes: a = a_t + 6 (v_t + v)/T + 12 (r_t - r)/T^2, where T runs from negative up to zero. |
| Same, with time to go t > 0 | COMPUTED | T = -t, so a = a_t - 6 (v_t + v)/t + 12 (r_t - r)/t^2. Acceleration is quadratic in time, so position is a quartic: closed form, any point at once, ideal for us. |
| Apollo 11 mission overview, https://www.nasa.gov/missions/apollo/apollo-11-mission-overview/ | SECONDHAND | Engine burn 756.3 s, from 50,000 ft (15.2 km). It puts high gate at 26,000 ft after 8 min, five miles out; this conflicts with the usual 7,500 ft (PRIOR). Take heights from Klumpp, not from here. |

## 5. How games and viewers plan, draw and warp

| Source | Label | What we take |
|---|---|---|
| Kerbal Space Program through kOS docs, https://github.com/KSP-KOS/KOS/blob/master/doc/source/structures/misc/timewarp.rst | READ | Warp steps 1, 5, 10, 50, 100, 1000, 10,000, 100,000; physics warp 1 to 4. In high warp only Kepler motion runs. A change of step takes almost 1 s. "Warp to" a time, and cancel, are basic commands. |
| kOS prediction, same docs | READ | The plan assumes each burn is done exactly. Speeds after a border are still told relative to the old body, a known trap: always name the body a speed refers to. |
| KSP settings pages, https://wiki.kerbalspaceprogram.com/wiki/Settings and https://forum.kerbalspaceprogram.com/topic/11297-different-conic-drawing-modes | SECONDHAND | Default 3 patches. Several drawing modes; players like mode 0, which draws the meeting orbit around the target planet itself, not at a "ghost" planet. Default mode 3 distorts the patch. |
| KSP warp limits, https://forum.kerbalspaceprogram.com/topic/217983-warp-limit-in-low-altitude-is-way-too-low and two similar threads | SECONDHAND (titles) | HATED: warp capped by height near small bodies. Players go to the space centre and back to get round it. |
| Better Time Warp mod, https://github.com/linuxgurugamer/BetterTimeWarpContinued | READ | Exists to lift the limits: slow motion "pretty good for cinematics", stop, fast warp in low orbit. |
| Kerbal Alarm Clock mod, https://github.com/TriggerAu/KerbalAlarmClock | READ | Exists so that players do "not warp past important times". |
| MechJeb warp control, https://github.com/MuMech/MechJeb2/blob/master/MechJeb2/MechJebModuleWarpController.cs and MechJebModuleWarpHelper.cs | READ | Rule: warp rate about equal to the seconds left until the event, so it slows by itself. Waits 2 s between increases. Targets: lowest and highest point, node, border, air entry, a time, with lead time. **If the player stops the warp, the autopilot does not start it again.** |
| Planning Node mod, https://github.com/HebaruSan/PlanningNode | READ | Complaint about calculators: beginners cannot see where the numbers come from. Good enough is a few dozen m/s; a bull's-eye mark shows the way out. |
| Astrogator mod, https://github.com/HebaruSan/Astrogator | READ | LOVED idea: all transfers from here at a glance, with time to burn and delta-v, one click to use. |
| Trajectories mod, https://github.com/neuoy/KSPTrajectories | READ | The base game does not draw the path after air braking or the landing point on the turning ground; players wanted both. |
| Principia, concepts page, https://github.com/mockingbirdnest/Principia/wiki/Concepts | READ | The same path looks quite different in each frame; let the viewer switch (planet, turning ground, planet-moon line). Fixed colours for past, prediction, plan (solid and dashed parts). A long history is pretty but may confuse. |
| Principia, flyby guide, same wiki | READ | Even experts stop the warp "a few minutes" before a burn. |
| PC Gamer and PC World reviews of KSP; Vatican Observatory post | SECONDHAND | LOVED: understanding. "Lightbulb moments", real spaceflight ideas one can play with; score 96. |
| KSP 2 review summary, https://vaporlens.app/app/954850/kerbal_space_program_2 | SECONDHAND | HATED: warp that runs past nodes or loses its state; clumsy node editing. |
| Orbiter manual: time, Transfer display, TransX, https://github.com/mschweiger/orbiter/tree/main/Doc | READ | Speed in tenfold steps from 0.1 to 100,000 (a year in about 5 min). Real time before burns; warp to about 5 min before. TransX plans in stages (leave, meet), each with its own view. |
| Orbiter technical reference, dynamics, same place | READ | When a step exceeds 1/1000 of an orbit (5.4 s in low orbit) it stops integrating the full motion and adds only disturbances to a Kepler orbit. We use pure Kepler, so any warp is exact. |
| Orbiter forum on TransX and IMFD, https://orbiter-forum.com/goto/post?id=552373 | SECONDHAND | HATED: two tools with different signs and results. "TransX tells me that I'm right on plan", the other disagrees. One plan, one truth, on every display. |
| Celestia, https://github.com/CelestiaProject/Celestia/blob/master/src/celengine/observer.cpp | READ | "Go to" is a straight flight in fixed time (5 s in one default start): exponential speed-up, optional even middle, mirrored braking. The camera turns between 25% and 75% of the trip with sine-squared easing. Goes to 1/10 of the distance if already near. |
| OpenSpace, https://github.com/OpenSpace/OpenSpace/blob/master/src/navigation/path.cpp, pathnavigator.cpp, avoidcollisioncurve.cpp | READ | Speed proportional to the distance to the nearer end body, damped within 3 radii. Look target: start body (first 20%), start to end (20 to 80%), then the end view. Turns 90 deg in about 5 s. Keeps clear of bodies (check from 5 radii, step aside 3 radii). Warns of a fast roll when "up" nears the view line. |
| OpenSpace docs, https://docs.openspaceproject.com/latest/using-openspace/navigation/camera-paths.html | SECONDHAND | Based on the thesis of Rossing and Broman 2020. Works between bodies, less well close to a surface. |
| SpaceEngine forum threads, https://forum.spaceengine.org | SECONDHAND | "Go to" with key G after a selection. Players ask for tours with a soft start and a speed setting. We found no official text on the flight curve: **gap**. |
| Outer Wilds: Game Informer review, Metacritic users, GameRant, Reddit | SECONDHAND | LOVED: match velocity, "perfectly still in relation to your target". HATED: autopilot flies into the Sun or rocks because it ignores bodies in between; brakes far too early and feels slow. |
| Elite Dangerous forum, https://forums.frontier.co.uk/goto/post?id=5691585 | SECONDHAND | HATED: overshoot ("loop of shame"). Remedy by hand: throttle to 75% at 7 s before arrival. A constant "7 seconds left" is a neat braking law: speed = distance / 7 s. |
| Hutton Orbital, https://www.pcgamer.com/i-survived-elites-most-gruelling-and-boring-rite-of-passage | SECONDHAND | 0.22 light years, 1 h 33 min of nothing. Some hate it, others say such scale makes the game special. Let the viewer choose the length. |
| No Man's Sky: PC Gamer on what it could learn from KSP | SECONDHAND | Travel is easy and without loading, but "desperately lacking" tension. We found no good player source on its pulse drive: **gap**. |

## 6. Camera and comfort

| Source | Label | What we take |
|---|---|---|
| van Wijk and Nuij 2003, Smooth and efficient zooming and panning, http://www.win.tue.nl/~vanwijk/zoompan.pdf | ABSTRACT | Best path between two views: pull back, move, close in, at constant perceived speed. |
| D3 zoom docs, https://github.com/d3/d3/blob/main/docs/d3-interpolate/zoom.md | READ | Curvature rho = sqrt(2) by default; near 0 is almost a straight line. The path length gives the natural duration, so time follows from the views. |
| Polymaps gist, https://gist.github.com/600164 | SECONDHAND | rho 1.42 and V 0.9, said to come from the user test in section 6 of the paper. |
| Reach and North 2018, https://arxiv.org/abs/1801.09358 | ABSTRACT | The original starts and stops abruptly. Ease the ends, and allow a change of target on the way. |
| Flash and Hogan 1985, minimum jerk (values from later papers) | SECONDHAND | s = 10t^3 - 15t^4 + 6t^5; top speed 1.875 x mean. Human reaches measure about 1.75. |
| RED, panning speed, https://www.red.com/red-101/camera-panning-speed | SECONDHAND | At 24 frames/s: at least 7 s for an object to cross the image. With a 60 deg wide view that is **8.6 deg/s** (COMPUTED). A guide, not a cliff; more frames per second allow more. |
| Smooth pursuit, Meyer et al. 1985 and reviews | SECONDHAND | Eyes follow well (gain 0.9 to 1.0) below 20 deg/s, and one study found gain 0.9 up to about 90 deg/s; beyond that they fall behind. |
| Camera motion in augmented reality, https://www.visionsciences.org/presentation/?id=3136 | ABSTRACT | Swinging view at 20, 30, 40 deg/s: sickness rises with speed. No safe limit given. |
| Terenzi and Zaal 2020 (NASA), https://ntrs.nasa.gov/api/citations/20200000787/downloads/20200000787.pdf | ABSTRACT | Turning (roll, yaw) disturbs at lower levels than moving along; people differ much. Threshold values not reachable: **gap**. |
| So, Lo, Ho 2001, https://www.ieda.ust.hk/dfaculty/so/pdf/So-et-al-2001a-HumanFactors.pdf | ABSTRACT | 96 people, 3 to 59 m/s in a virtual town: nausea and self-motion feeling grow up to 10 m/s, then stay level. |
| Meta comfort guides, https://developers.meta.com/horizon/design/locomotion-best-practices/ | SECONDHAND | Even speed is often fine; changes of speed are the problem. Keep them short and rare; darken the edges; offer a comfort setting. |
| 2001: Benson excerpt in Science Friday, https://www.sciencefriday.com/?p=44954 | SECONDHAND | At 24 frames/s quick camera moves flicker, so the crew kept them slow. Slowness also tells size. |
| Interstellar: fxguide, https://www.fxguide.com/fxfeatured/real-and-raw-the-miniature-fx-behind-interstellar/ | SECONDHAND | Cameras fixed to the ship: "attach the camera to the model". Ship still in frame, world turning behind. Look taken from real IMAX shuttle film. |
| Gravity: fxguide, https://www.fxguide.com/?p=46873 | SECONDHAND | First shot 13 min in most reviews, 17 min in Webber's own words, no cuts; wide, close and wide again inside one move. |
| Cassini's Grand Finale (Wernquist, JPL 2017), https://science.nasa.gov/missions/cassini/making-cassinis-grand-finale/ | SECONDHAND | Real mission images as a base; the dive alone was not enough, so the history comes first. A journey needs a before and an after. |
| Wanderers (Wernquist 2014), https://films.radiowest.org/film/wanderers | SECONDHAND | Real places from real maps and images. No text on lens or camera speed found: **gap**. |
| For All Mankind | none | Nothing useful found: **gap**. |

## 7. What this means for our design

Our conclusions from the tables, not quotations. The figures marked * are proposals to tune by eye.

1. **Solver.** Izzo with less than one turn as the default, up to two answers for each extra turn. Handle points in line and 180 deg by choosing the plane (use the departure world's orbital plane). Test with L1 to L13, M-A to M-C and random round trips.
2. **Offer few, named paths.** Compute many, show about three* (quick, thrifty, scenic) with time and delta-v, one click to go.
3. **Never through a body.** Check each arc against every body on the way, with a margin of 3 radii*. This is the loudest complaint about Outer Wilds.
4. **Warp from time to the next event.** Rate = seconds left / a chosen wait (about 5 to 8 s*), smooth, never stepped, with a floor and a cap by angular speed on screen. This makes overshoot impossible. On pure Kepler orbits no height limit is needed.
5. **The viewer has the last word.** If they stop the warp, it stays stopped until they ask again.
6. **Draw the arrival around the target world itself**, not at a ghost position, and say which body a speed refers to. One plan feeds line, clock and numbers.
7. **Camera.** Keep image motion below about 9 deg/s* for calm shots and 20 deg/s* always; avoid roll; ease in and out; turn the gaze from start body to target in the middle 20 to 80% of the leg. Speed proportional to the distance to the nearest body gives even perceived motion across all scales.
8. **Ride view.** Camera fixed to the ship with the world turning behind; long takes; pull back in the cruise, close in on arrival.
9. **Arrival.** Air braking as per-pass losses (or one narrow capture pass), landing as a quartic arc of about 11 min on a Moon-like world, time-lapsed. Both are closed forms, so any moment can be shown at once.
10. **Interface.** Time to next event, its name, warp rate, speed with its body: four small items are enough*.

## 8. Gaps

Not found or not reachable: error tables of patched conics against integration (NASA 1972, Reppert 2006), cybersickness thresholds in deg/s (Terenzi and Zaal), the user test in van Wijk and Nuij, SpaceEngine's flight curve, No Man's Sky player views, For All Mankind camera notes. All need a session whose network allows arxiv.org, ntrs.nasa.gov, nasa.gov, wikipedia.org, and the forum sites.
