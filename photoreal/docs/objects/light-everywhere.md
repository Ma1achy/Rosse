# Light everywhere

One package for light, sky, weather, air, water, lamps, film and the choice of hour, weather, lens and place: `photoreal/tools/light` (its README has the commands). The engine's side is branch `cloud/engine-light`, document `docs/ports/engine-light.md` there. Pictures: `cloud/light-everywhere-images`. This follows `cinematic-light.md`, whose summary, table 1 and last sections were never filled in on its branch; its code is what counts, and it lives on here.

**Why the light seemed lost.** Nobody undid it. Settlements, architecture and buildings began from the ground tracer as it was before the light was added; the peoples, studios and creatures forked the same program and added other things; the space jobs took only the film step. So the good light sat on one branch and every newer picture was drawn without it.

## 1. What each branch had, and how it changes over

Read on 24 December from each branch's tip. "Film" is the developing step, A the early copy of it, B the final one.

| Branch | Has of its own | Lacks | Change over |
|---|---|---|---|
| buildings, architecture | ground tracer from before the light, with skins and glass added; film B copied to `buildings/film` | shaded haze, broken cloud, shade of cloud, waves, lamps that light, chooser | merge this branch, take our `living-ground/draw/src/{main,scene}.rs`; call `light/film.py`; add `shaded 1` or call `picture.py`. TRIED: architecture |
| settlements | the same tracer, older water, a sky fix for views from space (now ours too); the old film `living-places/film.py` with shadows lifted by .2 | the same, and the film | the same, and our `sky.rs`; in `shoot.ts` replace the last call by `light/film.py`. TRIED |
| other-peoples, alien-technology, studio-peoples | tracer with creatures, crystal, fog bodies, living lamps (`more.rs`); film A | shaded haze, cloud, chooser | take the draw folder made by `light/switch/aliens-draw.patch` (put on that of creature-generator; needs `animals-2/light/hair.rs`), and our film |
| creature-generator | the same with an early copy of the light, and a second older tracer `draw-alien`; its judging pictures have a plain sun and sky of their own (`pic.rs`), which is fine for judging shapes | later cloud, lamps, chooser | `aliens-draw.patch`. TRIED: builds, its 13 tests pass. No picture was drawn with it |
| studio-worlds | the peoples' tracer with whole worlds' air and many suns compiled in; film B; things that hang in the sky (`sky.ts`), which is content and stays | shaded haze, chooser | by hand: its `main.rs` differs most. Until then our film and a low side sun |
| studio-life | two tracers: the ground one and `other-life/draw`; film of its own (`other-life/develop.py`), with a meter on the whole frame | all of it | film: `light/film.py`. Tracer: a class in `tracers.py` |
| plant-kinds | the ground tracer as it was | all of it | merges without a conflict |
| space-builders, space-stations, spacecraft, instruments | one tracer, `space-builders/src/trace.rs`; film B by import; exposure typed in by hand for each picture (`ev=`) | chooser; exposure for the lit thing | merge, take our `cinematic-light/develop.py`; `space-builders/develop.py` may become `film.FILMS['space']`; put `light/switch/space-builders-views.patch` in, so that the chooser grows a scene once. TRIED: space-stations |
| instruments | besides, clear air for its tracer (`src/sky.rs`), exact below the horizon | | keep: its tracer has none, and ours needs another number type |
| whole-weather | clouds of its own trade, seen in twelve bands; film in `sky-light/camera.py` and a meter in `develop.py` | the shared curve | only the last step: give its colours to `film.develop`. Its clouds are better than ours and stay |
| cloud-life | the descent's march; film in `giant-descent/film.py` | the same | the same |
| world-atlas | records and line drawings, no light | nothing | nothing |

Merges of these branches with this one were tried with `git merge-tree` for all seventeen. Long lines make git see conflicts where there are none: `light/switch/merge_words.py OURS BASE THEIRS OUT` merges by words.

**Numbers that clash.** Materials 6 and 7 are built skin and glass in one family of forks, crystal and molten rock in the other. In the joined tracer built things have 40 and 41 as well; `buildings/matter.ts` should write those.

## 2. The package

- **One call.** `python3 picture.py THING.scene OUT` picks hour, weather, stand, lens and exposure, and keeps the choice as data.
- **Default.** The sun goes along its own path for a latitude and a day; only heights of about 4 to 27 degrees are tried, and dusk at -4 when the thing has lamps. A sun more than 140 degrees from where one looks, or higher than 38, scores nothing: never noon from the front.
- **What it scores** (weights OURS): change of light over the thing with its colours divided out; share of it in sun; how it stands out from what is behind; size in the frame; three planes; spread of tones; the hour. Lit walls as bright as the air behind them, or met square on by the sun, count less.
- **What it looks at.** Given only a maker's camera, it takes what stands upright in the middle of the frame. Of a long low thing it shows a stretch from close by.
- **Exposure** is set on the sunlit part of the thing. Where the sun finds only a small part, it opens up by as much as 1.1 stops; an evening is printed darker than a day. No shadow is lifted.
- **Lamps** are new: all that glows in a scene is found and asked for directly. Tested against paths that hit a lamp by luck: within 8 %.
- **Faster:** the sky's table of depths towards the sun is read, not walked: a draft of 160 x 100 fell from 1.15 s to .34 s here (four cores, MEASURED). It is within 1 % of the walk, dusk included.
- **Clouds** changed: walls lean, floors sag, and light goes through a deep cloud as 1 / (1 + .11 depth), the two-stream law, in place of a constant. Flat grey floors were the first judge's worst fault.

Tests: 21 in Python, 10 in the tracer.

@@PROOF@@
