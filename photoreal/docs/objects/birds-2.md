# Birds 2: the feather system, and six birds with it

24 Dec 2026. Code: `photoreal/tools/objects/feathers/` (the system) and `photoreal/tools/objects/birds-2/` (the birds). Pictures: branch `cloud/birds-2-images`.

**What to know first**

- Every feather is grown: shaft, barbs, down. A robin has about 2 800 feathers and 1.2 million barb strips, a drake mallard 9 600 and 4.7 million. There are no textures.
- Colour is a dose of pigment or a layer thickness on each feather, asked for at every point where light lands.
- Six birds are drawn: drake and duck mallard, kingfisher, robin, barn owl, grey heron. **None passes as a photograph.** @JUDGE@
- Trunk, neck and legs come from the shared body builder of `cloud/animals-2`. Head and bill are ours.
- **Nothing has run on a graphics card.** Costs in section 7 are counts, not times.
- **No paper could be opened.** The network allowed searches but refused every page. All sources are search summaries. Numbers from memory are marked.
- The other kinds of `birds` were **not** brought over, because the first six do not hold yet at 1 m.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: worked out here. COUNTED, MEASURED: by our own code on our own output. OURS: our choice.

## 1. What gave the old portraits away

Seen at full size in `cloud/birds-images`, `portraits/`.

| Bird | First things seen |
|---|---|
| Mallard | Neck base torn into brown flaps with holes. Breast meets flank at a straight vertical cut. White collar is one spike |
| Kingfisher | Bill is a thick cone with a hard seam at the face. Breast is a smooth egg with flat scales. Wing is a zigzag-edged plate |
| Robin | Breast is cut-paper flakes with black cracks. Wing is a small plate without flight feathers. Ringed, bulging eye. Feet are coils |
| Heron | Neck is a hose. Feathers are shingles of one size from head to belly |
| Eider, goose, teal | Colour borders run as clean lines through smooth shells |
| Swan, flamingo, cormorant | Neck an even pipe; no change in feather size along it |
| Eagle, peregrine, puffin, macaw | Loose chips at the nape; eye is a ball set on the head |

**Shared causes.** One shell stood for one feather, so nothing was smaller than a feather. Colour was cut by lines in body space. The surface had no bones under it. Bill and eye touched the head but did not grow out of it.

## 2. Feathers

### Grown, not painted (`vane.rs`)

- **Shaft:** tapering, a little above the vane, polished.
- **Barbs:** each a curved strip as wide as its barbules reach. Neighbours are the same curve moved along the shaft, so their free room is the step times the sine of the barb's direction (DERIVED). The strip is a tenth wider than that: hooked barbs close into one surface, loose ones leave gaps.
- **Zip:** the share of each barb that hooks to the next. About 0.97 in flight feathers, 0.45 to 0.7 on the body, 0.12 in an owl's face.
- **Tip:** the last barbs run on past the end of the shaft and close between them. Before this every feather ended in a small V-shaped notch, and the breast looked like fish skin.
- **Down:** the lower third, loose, in all directions.
- **States:** wet (barbs draw into bundles, less light scattered, darker), worn (broken tips, bleached ends, more splits), moult (shorter, in a waxy sheath), fluffed or tight.

### Laid without cutting through each other (`lie.rs`)

A feather is a sheet over the skin whose height rises evenly from root to tip. If all rise at one slope, two that overlap are shifted copies, and the front one is higher everywhere.

| Laid how | Overlaps where two feathers cut through each other (MEASURED, 110 feathers on a ball) | Mean depth |
|---|---|---|
| Even slope, arched, no tilt | 6.5 % | 0.65 mm |
| **Even slope, all leaning one way like tiles (used)** | **0.4 %** | 0.01 mm |
| Slopes at random | 7.0 % | 0.30 mm |

The film systems reach the same end by other means: a constraint surface for each feather, or layering in order (sources 13 to 16). This figure is for an even patch. On the finished birds it was not measured, and crossings can be seen at the bend of the wing.

### Sown by tract (`coat.rs`)

- Roots are darts on the skin, no two nearer than the tract's own spacing. Sizes change smoothly: a robin's crown feather is 7 mm, its belly feather 16 mm.
- 18 tracts, from lores to undertail, found from the place on the body.
- The feather follows the way the coat grows, which comes from the bones: back along the trunk, down the neck, away from the bill on the head, outward from the eye on an owl's face.
- **Colour follows the visible part.** A feather's place is measured four fifths along it. Using the root shifted every border by most of a feather length.
- Borders break up feather by feather, since each feather has its own small offset and dose.

### Light (`pigment.rs`)

- Kubelka and Munk's closed form for a layer of finite thickness gives light sent back and let through. The sum never passes one (tested in three bands, dry and wet).
- Melanins, two carotenoids, a sponge blue with little change by angle, and a stack of melanin rods whose peak moves as `sqrt(1 - sin2/n2)`.
- The mirror of a vane is drawn out across the barbs, as on brushed metal.
- Pigment doses are ours, set by eye against field-guide descriptions.

## 3. The wing (`wing.rs`)

One plan: ten primaries, 6 to 18 secondaries, 3 to 4 tertials, primary coverts, thumb feathers, greater, median and 4 to 6 rows of lesser coverts, and the rows underneath. The wrist's opening turns every quill, as the tendon sheet does in a pigeon (source 10).

- The inner feather lies on the next one outward, shut and spread (tested).
- From shut to spread in 40 steps no tip moves more than 10 mm in one step (MEASURED, mallard-sized wing). It is one motion.
- Shut, the wing is laid on the flank. Quills are stiff past their middle and run straight on. Scapulars and a duck's flank feathers pass over it, the rest of the coat is pressed flat under it.
- In the air the tips bend up under load, leading edges twist down, and primaries open like slats as the wing rises.

## 4. Bodies

`flesh.rs` writes a record for the shared builder in the wanted posture: trunk, 14 to 17 neck bones, femur, tibia and shank, the arm, the keel; breast, thigh and leg muscles are the builder's own. Girths are read off our outline volumes.

| Bird | Wing, mm: ours (published) | Bill | Tail | Middle of the body from the feet |
|---|---|---|---|---|
| Robin | @W1@ (69-75 SEARCH) | 13 (10-15 PRIOR) | 57 (55-67 SEARCH) | +0.2 mm |
| Kingfisher | @W2@ (76-82 SEARCH) | 37 (33-40 PRIOR) | 36 (33-40 PRIOR) | +2.1 mm |
| Drake mallard | @W3@ (265-295 SEARCH) | 56 (50-61 SEARCH) | 86 (80-95 PRIOR) | afloat |
| Duck | @W4@ (252-278 SEARCH) | 53 (47-60) | 81 (75-95 PRIOR) | afloat |
| Barn owl | @W5@ (268-296 SEARCH) | 14 | 110 (107-126 SEARCH) | +1.7 mm |
| Grey heron | @W6@ (428-485 PRIOR) | 121 (105-141 SEARCH) | 165 (157-185 PRIOR) | +22 mm |

- The wing is measured as ringers do, wrist to longest tip. All offsets are well inside the middle toe's length.
- **No scale drawing could be opened, so no outline was overlaid.** That step of the brief is not done. Lengths were checked; outlines were not.
- The builder's skin mesh was not used: only its flesh, asked as a distance. Our birds are laid on flesh plus coat, not on slid and folded skin.

**Grey models, one fresh judge:** heron, robin and kingfisher named rightly; owl as "probably barn owl"; the duck only as "a duck, but only just". They were made on the earlier flesh and were not judged again on the shared one.

## 5. Faces and feet

- The bill is two sheaths that start inside the head, with a mouth line, a real hollow for the nostril, horn colour by place. Feathers thin out toward it.
- The eye sinks into a socket in the flesh and stands out by a set share. Two lids with an edge, light bent through the cornea to an iris that lies behind it.
- Feathers stop short of the eye (tested: at most 0.5 % of nearby barb points lie before it).
- Shanks have overlapping plates in front and a net of scales behind. Toes wrap the twig joint by joint.
- **Missing:** rictal bristles, a separate cere, eyelashes, the inner eyelid.

## 6. Places and flight

**Heron at first light.** Sun 7 degrees high, from the front of the bird and to the side; mist 0.6 m deep; a bed of reeds behind; subject the head and neck. Water mirrors, takes in light and has a light ripple.
**Kingfisher leaving the water.** Sun 27 degrees high from the camera's left, bank in its own shade. Drops fly as thrown bodies from the hole, the tail and the wing tips.
**Flight clip.** The barn owl flies through the shared motion system: 4.4 beats a second at 5.5 m/s (DERIVED there), fastest wing tip 10 m/s (MEASURED). The body's coat is grown once; wings and tail are grown anew for each frame.

No proof sheets with each effect off were made for both places, only what `off=` can show in the tracer. @PROOF@

## 7. Detail and cost (COUNTED)

| Barbs drawn | Robin: strips, MB | Kingfisher | Drake mallard |
|---|---|---|---|
| every one | 1.19 M, 44 | 1.28 M, 47 | 4.74 M, 173 |
| every 2nd, twice as wide | 0.60 M, 22 | 0.65 M, 24 | 2.40 M, 88 |
| every 4th | 0.31 M, 11 | 0.34 M, 12 | 1.23 M, 45 |
| every 8th | 0.17 M, 6 | 0.20 M, 7 | 0.66 M, 24 |

Growing a robin takes 2.9 s and a mallard 8.2 s on four cores (MEASURED while other work ran). That is a background job.

**Proposed for the engine (DERIVED, not built).** 3024 pixels across 60 degrees gives 2 600 pixels for a metre at 1 m.

| Level | Used when | Drawn | Mallard triangles | Memory |
|---|---|---|---|---|
| 0 | a barb is over 0.7 px: mallard within 1.3 m | barbs near the eye only, by feather; rest level 1 | about 1 M in view | 40 MB, streamed |
| 1 | to 5 m | one bent card a feather, 6 x 2 cells, with a stored barb map shared by tract | 230 000 | 9 600 x 48 B + 4 maps |
| 2 | to 20 m | cards for wing, tail and outline; shell with barb direction and dose elsewhere | 25 000 | 0.6 MB |
| 3 | to 100 m | skinned shell, dose by point | 2 000 | 0.1 MB |
| 4 | under 12 px | about 40 triangles, 12 stored steps of the beat | 40 | shared |
| 5 | under 1.5 px | a dot: size, mean dose, share of the pixel covered | point pass | 16 B |

A band change redoes only `look`. Shader work for one feather point: one pattern (up to 4 noise reads), three layers with one `sinh` each, one mirror. Store the dose by feather and the pattern by tract, and this falls to one map read and three closed forms. Blending between levels is not designed beyond this table, and no clip shows it.

## 8. Rounds

| Round | Worst fault | Mended by |
|---|---|---|
| 1 | Holes in skin, eyes buried, tail a rag | finer net, eyes seated in the flesh |
| 2 | Slate flakes on breasts | finer barbs, coat pressed under the wing |
| 3 | Shut wing hidden or bent round the body | stiff quills, coat above and below it |
| 4 | Parting between head and neck showed down | flow that turns gradually; colour by the visible part |
| 5 | Blind judge, 3 to 5 of 10: wing a slab, toes grip nothing, vanes like combs | grip, closed vanes |
| 6 | Notched feather tips read as scales | barbs that close the tip |
| 7 | Places flat and dull | side light, light thrown forward by drops, less mist |
| 8 | Bodies on the shared flesh: lumps at breast and shoulder | girths read off the outline, thinner breast muscle |
| 9 | Heron without crest; pale feather bases on faces | long nape plumes; shorter bases on the head |
| 10 | Blind judge, old and new mixed without names: **new 4 to 6, old 2.5 to 3**; the shut wing again | crisp covert edges, no stray tuft at the bend, patterns placed on the visible tip |
@ROUND11@

One picture of each is in `rounds/`.

## 9. What still gives each away

@FAULTS@

## 10. How others do it

| Source | Taken |
|---|---|
| Film systems (11 to 17) | work by body region; groom, then layer, then move; crossings are the main cost |
| Appearance papers (18 to 20) | mix barbs and barbules by share of area; barbs alone are not enough. **We draw barbs but not barbules**: they enter only as a normal that slopes from the rib and as width |
| Bird artists and field guides (21 to 24) | posture and masses first; groups with soft borders; coverts like roof tiles; the shut primaries go under the secondaries; an eye wrongly placed ruins the head |

## 11. What the next pass should do

1. The shut wing. Lay it from a drawing of each kind, feather by feather, on its own smooth surface, not on the bumps of the flank.
2. Overlay outlines on scale drawings from side, front and above.
3. Bills: ragged edge of skin and bristles at the base, ridge and nail, wear.
4. Barbules in the light law, with hiding between barbs at a slant (source 18).
5. Sleeping, preening and scolding postures; a second owl clip with a landing.
6. The levels of section 7 in the engine, with a clip that shows no jump.
7. Then the other 70 kinds.

## 12. Sources

All SEARCH: only summaries were read.

1. [Intersecting feather rows on mallard-sized birds, Condor 1961](https://sora.unm.edu/sites/default/files/journals/condor/v063n05/p0365-p0385.pdf): feathers stand in crossing rows; order of overlap.
2. [House wren feathering, Boulton 1927](https://sora.unm.edu/sites/default/files/journals/auk/v044n03/p0387-p0414.pdf): tracts and bare strips.
3. [Pterylography of Passer, Clench 1970](https://sora.unm.edu/sites/default/files/journals/auk/v087n04/p0650-p0691.pdf): tract outlines.
4. [Counts of contour feathers, Wetmore 1936](https://digitalcommons.usf.edu/cgi/viewcontent.cgi?article=13794&context=auk): 11 903 on a duck mallard (Knappen). Ours has 8 900.
5. [Contour feathers of water birds](https://www.intechopen.com/chapters/1138934): 100 000 to 150 000 a square metre; number against mass.
6. [Barb and barbule sizes, Biosis 2021](https://eaapublishing.org/journals/index.php/biosis/article/download/161/232/513): barbules 0.6 mm long, 0.036 mm apart, 30 to 45 degrees; barbs 0.43 mm apart.
7. [Unzipping bird feathers](https://pmc.ncbi.nlm.nih.gov/articles/PMC3899865/): barbs part and hook again.
8. [Barb geometry of asymmetric feathers, Feo, Field and Prum](https://www.researchgate.net/publication/272189328_Barb_geometry_of_asymmetrical_feathers_reveals_a_transitional_morphology_in_the_evolution_of_avian_flight): leading barbs lie at a smaller angle. Not yet modelled.
9. [Wetting of feathers](https://pmc.ncbi.nlm.nih.gov/articles/PMC4032543): spacing against thickness of barbs.
10. [Morphing wings, Chang and Matloff 2020](https://www.engineering.iastate.edu/~shermanp/AERE355/AERE331/Morphing%20Wings%20and%20Underactuated%20Feathers%201_17_20.pdf): the wrist's angle sets 20 quills.
11. [Pixar feather talk 2026](https://research.pixar.com/docs/2026.SiggraphTalks.PCB.pdf): groomed by body region.
12. [Hummingbird, DreamWorks 2019](https://research.dreamworks.com/wp-content/uploads/2019/10/talk_hummingbird_abstract.pdf): groom, layer, save; flight feathers modelled apart.
13. [Collision-free feathers, Weber and Gornowicz](https://patents.google.com/patent/US8982157): one constraint surface for each feather; warns of popping.
14. [Penetration-free feathers in Rango](https://history.siggraph.org/?p=140701): the same in production.
15. [Layering method, DreamWorks](https://patents.justia.com/patent/7649535): an ordering function.
16. [Feathering with collision control, 2015](https://diglib.eg.org/xmlui/handle/10.1111/cgf12766): order as a graph, heights solved.
17. [Groomed feathers, MPC 2019](https://history.siggraph.org/?p=82813): a few barb designs reused.
18. [Surface model for pennaceous feathers, 2024](https://diglib.eg.org/items/f10b3b45-cdc0-445c-827e-27d316e7d9b4/full): hiding between barbs and barbules in closed form.
19. [Microstructure-based feather rendering, Baron and others](https://par.nsf.gov/servlets/purl/10410844): barbs as curves lack part of the look.
20. [Artistic rendering of feathers, DreamWorks](https://research.dreamworks.com/wp-content/uploads/2018/07/67-xie-Edited.pdf): barbs as strips on the vane.
21. [Drawing birds, North Inlet guide](https://northinlet.sc.edu/wp-content/uploads/2022/04/cnps_drawing-birds.pdf): posture first, then feather masses and their creases.
22. [Bird topography, BTO](https://ociweb.bto.org/sites/default/files/field_craft_bto_news_summer_2024.pdf): body feathers and scapulars hide the lesser coverts at rest.
23. [Covert feathers](https://en.wikipedia.org/wiki/Covert_feather): order of rows.
24. [Feather Atlas glossary](https://www.fws.gov/lab/featheratlas/glossary.html): names and places of flight feathers.
25. [Colours of mallards, Stavenga and others 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5582130/): stacks of melanin rods in the barbules; period and cortex set the colour.
26. [Duck wing patch](https://pmc.ncbi.nlm.nih.gov/articles/PMC3405756): film and lattice.
27. [Kingfisher feathers, Stavenga and others 2011](https://cob.silverchair.com/jeb/article-split/214/23/3960/10597/Kingfisher-feathers-colouration-by-pigments-spongy): orange grains; sponge of two sizes for cyan and blue.
28. [Mallard, BTO](https://www.bto.org/understanding-birds/birdfacts/mallard): wing and weight of both sexes.
29. [Kingfisher, BTO](https://www.bto.org/understanding-birds/birdfacts/kingfisher): wing, weight.
30. [Robins on the Baltic coast](https://sbwp.ug.edu.pl/wp-content/uploads/2016/03/ROSINSKA2007B.pdf): wing, tail.
31. [Barn owl, ABSA](https://absa.asn.au/wp-content/uploads/2017/04/Eastern-Barn-Owl.pdf): wing, tail, shank.
32. [Facial disc](https://en.wikipedia.org/wiki/Facial_disc), after Koch and Wagner 2002: open face feathers, dense ruff.
33. [Grey heron skeletons, Slovenia 2016](https://www.dlib.si/stream/URN:NBN:SI:DOC-HJNEEZLW/e23b4165-fde4-4eb1-95c2-4a04a0bfaae0/PDF): bill; the sixth neck bone joined to the fifth.
34. [Heron necks scale evenly](https://sicb.org/?p=42524): 17 neck bones.
35. [Grey heron, Heron Conservation](https://www.heronconservation.org/herons-of-the-world/list-of-herons/grey-heron): length, weight, marks.
36. [Moult in birds, BTO](https://www.bto.org/sites/default/files/moult-in-birds-web.pdf): ducks drop all flight feathers at once; most birds from the inside outward.
37. [Feather wear](https://absa.asn.au/wp-content/uploads/2021/09/Cor-Vol-14-Pg141-147_FeatherAbrasion_MoultStudies.pdf): outer primary tips wear first.
38. [Bending of primaries under load](https://umimpact.umt.edu/en/publications/passive-aeroelastic-deflection-of-avian-primary-feathers/): bend and twist together.
39. [Tarsus scales, Coues 1884](https://etc.usf.edu/clipart/keyword/plover-tarsus): plates in front, net behind.
40. [Standing posture and middle of mass](https://pmc.ncbi.nlm.nih.gov/articles/PMC3915051): level thigh, knee inside the feathers.
