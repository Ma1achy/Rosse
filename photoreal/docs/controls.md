# Controls

Every action of the universe can be done by keyboard and mouse, by a controller or by touch, and each can be given another key or button. The rest of
the code asks for **actions** and never for a key. The modules are in `src/controls`; the interface is built elsewhere and takes them over.

Try it without a graphics card: `npx vite`, then `/tools/controls/index.html`. Check it: `npx vitest run tests/unit/controls` and
`node tools/controls/check.mjs [folder for pictures]`.

## The way of a press

    browser.ts, pads.ts  ->  hands.ts  ->  Said  ->  pilot.ts (the one camera), wish.ts (the visitor on foot), your own code
    what happened, when      steps of 1/120 s        what is asked for, by name

| Module | What it does | Needs a page |
|---|---|---|
| `actions.ts` | The table of actions: name, kind, where it works | no |
| `inputs.ts` | Names of keys, buttons, sticks, gestures; what the browser keeps for itself, with the reason; what fits what | no |
| `defaults.ts` | Bindings to begin with; the sets for one hand; what can never be lost | no |
| `profile.ts` | One person's changes: clashes, swap, clear, reset, feel, the small file, the store | no |
| `hands.ts` | From events to `Said`, step by step: dead zone, curve, smoothing, held or toggled, chords, double presses | no |
| `pads.ts` | Several pads as one, names, coming and going, learning an unknown one, shaking | no |
| `rebind.ts`, `capture.ts` | Changing one binding: listen, refuse with a reason, ask about a clash, swap | no |
| `pilot.ts` | Moves the camera of `rosse-core/camera.ts`; the map; looking about; drawing between steps | no |
| `track.ts` | A flight as a small file, flown again bit for bit | no |
| `wish.ts` | `Said` as the wish of `solid/visitor.ts` (cloud/solid-ground) | no |
| `picture.ts` | Our own drawings of keys and buttons, one bit a pixel; words; the letters of the user's board | only `svg()` output |
| `browser.ts` | Listens to keyboard, mouse, wheel, trackpad, fingers | yes |
| `shared.ts` | The one set of hands of the page, with its store | yes |
| `nav.ts`, `menu.ts`, `tray.ts` | Walking a page with a pad; our small page of bindings; keys on the screen and the list of all actions | yes |

## For the branch that builds the interface

`tools/controls/page.ts` is a whole small example, `src/ui/camera-controls.ts` the one in the app. In short:

    setContext(d => menuIsOpen ? 'menu' : onFoot ? 'foot' : camera.mode === 'fly' ? 'fly' : 'orbit');
    listenPointer(canvas, e => hands.say(e), { place }); listenKeys({ hands, layout, context });
    // once a frame
    pads.read(navigator.getGamepads?.() ?? [], now - 1);
    pilot.frame(camera, hands, now, said => { for (const id of said.struck) DOES[id]?.(); });
    draw(); pilot.settle(camera);

- **Your own page of bindings:** keep `rebind.ts` and drop `menu.ts`. `new Rebind({ hands, words, asked, ended })`, then `start(slot, device, place)`,
  `tick(now)` once a frame, `swap()`, `cancel()`, `clear()`. `asked` brings the reason or the clash to show; `ended` the sentence to say.
- **Hints:** `hintFor(hands.profile.all(slot), hands.device)` gives the binding for the device in the hand, `drawing()` its picture. `hands.onDevice` says when it changes.
- **A button on the screen** does an action with `hands.ask(id)`, or holds one with `hands.force(slot, true)`.
- **When a page opens or the view is left,** call `hands.let()`: all is let go.
- **An action nothing answers yet** belongs in the `idle` set: it stays in the list, marked.
- `Map` is done by `pilot.ts`. An interface with its own map can take `map` out of what it hands to the pilot; `pilot.state.pulled` says where one stood.

**A new action:** one line in the table of `actions.ts`, one in `defaults.ts`, then what it does where `struck`, `held` or `axis()` is read. The tests then
find a clash, a missing pad button, or a key that belongs to the browser. Write the table below anew with `WRITE_DOCS=1 npx vitest run tests/unit/controls/docs.test.ts`.

**Kinds.** `press` happens once. `hold` lasts while it is down, or until pressed again if the person likes that better. `axis` goes between two ends.
`pair` is two axes, x right and y **down**. An axis gives a level, -1 to 1, or with `rate` an amount for this step.

## The table

Names as on a letters pad: LB held is the second layer, the left middle button (View, Select, Share) held the third. Keys are places on the board, written as on a US one.

<!-- table -->
| Action, kind | Where | Asks for | Keys | Mouse | Pad | Touch |
|---|---|---|---|---|---|---|
| `turn` pair | orbit, fly, foot | Turn |  | Drag, Move (pointer held) | Right stick | One finger |
|  |  | Turn up | Up arrow |  |  |  |
|  |  | Turn down | Down arrow |  |  |  |
|  |  | Turn left | Left arrow |  |  |  |
|  |  | Turn right | Right arrow |  |  |  |
| `move` pair | fly, foot | Move |  |  | Left stick | Left thumb |
|  |  | Move ahead | W |  |  |  |
|  |  | Move back | S |  |  |  |
|  |  | Move left | A |  |  |  |
|  |  | Move right | D |  |  |  |
| `rise` axis | fly | Sink | Shift |  | LT | Screen key 2 |
|  |  | Rise | Space |  | RT | Screen key 1 |
| `roll` axis | fly | Roll left | Q |  | LB + LT |  |
|  |  | Roll right | E |  | LB + RT |  |
| `speed` axis | fly | Fly slower | [ | Wheel down, Pinch closed | Cross down | Pinch closed |
|  |  | Fly faster | ] | Wheel up, Pinch open | Cross up | Pinch open |
| `cruise` press | fly, foot | Keep going | B |  | LB + Left stick pressed |  |
| `look` hold | fly | Look about | Z | Right button | Right stick pressed |  |
| `pan` pair | orbit | Slide the view |  | Right drag, Shift + Drag | Left stick | Two fingers |
|  |  | Slide up | W |  |  |  |
|  |  | Slide down | S |  |  |  |
|  |  | Slide left | A |  |  |  |
|  |  | Slide right | D |  |  |  |
| `dolly` axis | orbit | Farther | Q | Wheel down, Pinch closed | LT | Pinch closed |
|  |  | Nearer | E | Wheel up, Pinch open | RT | Pinch open |
| `centre` press | orbit, fly | Centre on this | C | Double click | LB + Right stick pressed | Double tap |
| `circle` press | orbit, fly | Circle or fly | F |  | Left stick pressed | Screen key 3 |
| `land` press | fly, foot | Walk or fly | X |  | Y | Screen key 4 |
| `run` hold | foot | Run | Shift |  | Left stick pressed | Screen key 2 |
| `jump` hold | foot | Jump | Space |  | A | Screen key 1 |
| `crouch` hold | foot | Crouch | C |  | B | Screen key 3 |
| `zoom` axis | orbit, fly, foot | Wider | - | Alt + Wheel down | Left middle button + Cross down |  |
|  |  | Closer | = | Alt + Wheel up | Left middle button + Cross up |  |
| `focus` axis | orbit, fly, foot | Focus near | 1 |  | LB + Cross left |  |
|  |  | Focus far | 2 |  | LB + Cross right |  |
| `exposure` axis | orbit, fly, foot | Darker | 3 |  | LB + Cross down |  |
|  |  | Brighter | 4 |  | LB + Cross up |  |
| `wave` axis | orbit, fly, foot | Bluer light | 5 | F + Wheel down | Left middle button + Cross left |  |
|  |  | Redder light | 6 | F + Wheel up | Left middle button + Cross right |  |
| `shutter` press | orbit, fly, foot | Take picture | P, Shift + P |  | RB | Three-finger tap |
| `wheel` press | orbit, fly, foot | Mode wheel | V |  | Left middle button |  |
| `find` press | orbit, fly, foot | Find | / |  | LB + A |  |
| `inspect` press | orbit, fly, foot | Inspect | I |  | X |  |
| `measure` press | orbit, fly, foot | Measure | N |  | LB + X |  |
| `map` press | orbit, fly, foot | Map | M |  | LB + B |  |
| `journey` press | orbit, fly, foot | Go there | G | Shift + Double click | Left middle button + A |  |
| `warp` press | orbit, fly, foot | Warp | J |  | LB + Y |  |
| `slower` press | orbit, fly, foot | Time slower | , |  | Cross left |  |
| `faster` press | orbit, fly, foot | Time faster | . |  | Cross right |  |
| `stop` press | orbit, fly, foot | Stop time | T |  | LB + RB |  |
| `settings` press | orbit, fly, foot | Settings | O, Shift + H |  | Right middle button |  |
| `controls` press | orbit, fly, foot | Controls | K |  | Left middle button + Right middle button |  |
| `all` press | orbit, fly, foot | All actions | L |  | LB + Left middle button | Two-finger tap |
| `help` press | orbit, fly, foot | Help | Shift + / |  | LB + Right middle button |  |
| `hide` press | orbit, fly, foot | Hide interface | H |  | Left middle button + B |  |
| `leave` press | orbit, fly, foot | Step out | Esc |  | Left middle button + X | Tap |
| `lock` press | fly, foot | Hold the pointer | ` |  | Left middle button + Left stick pressed |  |
| `surprise` press | orbit, fly | Surprise | R |  | Left middle button + Y |  |
| `link` press | orbit, fly | Copy link | Shift + C |  | Left middle button + Right stick pressed |  |
| `undo` press | orbit, fly | Undo | Ctrl + Z |  | Left middle button + LB |  |
| `redo` press | orbit, fly | Redo | Ctrl + Y |  | Left middle button + RB |  |
| `menuup` press | menu | Up | Up arrow |  | Cross up, Left stick up |  |
| `menudown` press | menu | Down | Down arrow |  | Cross down, Left stick down |  |
| `menuleft` press | menu | Left | Left arrow |  | Cross left, Left stick left |  |
| `menuright` press | menu | Right | Right arrow |  | Cross right, Left stick right |  |
| `pageback` press | menu | Page before | PgUp |  | LB |  |
| `pagenext` press | menu | Next page | PgDn |  | RB |  |
| `erase` press | menu | Clear | Del, Backspace |  | X |  |
| `accept` press | menu, typing | Accept | Enter |  | A |  |
| `back` press | menu, typing | Back | Esc |  | B |  |
<!-- end of table -->

By touch, what has no gesture or key of its own is in the list of all actions (two fingers tapped, or the button with three dots), which can do every one of them.

### Why these

- **Keys that were there stay:** W A S D, Space and Shift, Q and E, F, G, R, H, the wheel. New ones took free places.
- **M is the map,** as in Kerbal Space Program [6]. The same key leads back to where you stood, to the last bit. Measuring moved to N, its neighbour.
- **Comma and period are time,** also as there [6]. T stops it. `/` finds.
- **Sticks: left goes, right looks; triggers rise and sink** because they are the only other parts that know *how much*. Rolling is rare here, so it takes the second layer.
- **A layer costs one held button and never more.** Fifty actions do not fit sixteen buttons. Nothing needs three.
- **What is struck and also held for something else is struck on letting go,** if nothing was done with it meanwhile (F: circle, or with the wheel the wavelength).
- **Never to be lost:** arrows, Enter, Esc, the cross, the lowest and right face buttons in menus, and the right middle button for settings.
- **Refused, with the reason shown:** Esc, Tab, F1 F3 F5 F6 F7 F11 F12, Ctrl or the command key with letters (undo and redo excepted), Alt with keys, lock keys, the browser's back and forward buttons, the middle button of a pad.

## What the hands from other branches need

| Branch | Asked of the hand | Given by |
|---|---|---|
| solid-ground | go, turn, rise, run, jump, crouch, fly, land | `wish(said, flying)`, one for each step; replaces the key, pad and touch functions of `solid/controls.ts` |
| orbital-travel | choose a goal; free look that hands back softly; pause; slower, faster, back in time | `journey`, `turn` or `look`, `stop`, `slower`, `faster`; below the slowest pace `slower` should turn time round |
| fast-travel | cancel, turn back, skip, change of drive | `leave`, `journey` again to skip, `warp` |
| ship-and-manoeuvres | any touch ends Watch; the ship's lag on top of the hand | `isSaid(said)`; the lag belongs after `Said`, so a kept flight stays true |

`inspect`, `measure`, `warp`, `focus`, `land`, `run`, `jump` and `crouch` have no answer in the app yet and say so.

## Feel

- **Steps.** The hand is read in steps of 1/120 s of the person's own time, whatever the frame does [11]. A frame that took longer than 0.1 s counts as 0.1 s: held things do not leap.
  What was turned by mouse is paid in full, at most 0.12 rad a step. Between steps the view is drawn a part of a step ahead, and that part is taken back.
- **Dead zone** round and rescaled, so the answer starts at 0 and not with a jump [9]. 12 % by default, full at 96 % of the way since worn sticks fall short. Curve: power 2.
- **Speeds** apart for stick, mouse, finger and keys; each axis can be turned round, for stick and mouse apart.
- **Speed follows the distance to things,** as free flight did before: that law is in the camera and was not changed.
- **A long lens** turns less, so that the picture crosses at the same speed.
- **Shaking** is off until asked for, and then only confirms a change in the menu. Nothing in the world uses it yet.

## The same every time

`Said` is rounded: levels to 1/1024, amounts to 2^-20. The camera's way uses only + - * / and roots (`universe/det.ts`), because `Math.sin`, `Math.atan2` and `Math.hypot` may differ
in the last bit from browser to browser. The tests fly one flight at 30, 60, 90, 120, 144 Hz and at uneven frames, from its record and from a file: the same bits.
Its sum is compared between Node and Chromium. Firefox and Safari were not tried. A record holds actions, not keys, so it survives new bindings; it does not survive a renamed action.
Flights near a planet read `src/photometric` code for the height of the land, which was not looked at for this.

## Access

Hold or press once, for each held action. A left and a right set for one hand on the board or on the pad. Double presses from 0.2 to 1.2 s. No action needs three keys.
All of the menu works by keys alone and by pad alone; with a pad, waiting 8 s keeps the old button. Everything on the page has a name for screen readers.
The guidelines asked for remapping inside the game even where the system offers it, and another way for every long hold [7, 8].

## Direct key handlers that were moved

| Where it was | What it did | Now |
|---|---|---|
| `ui/camera-controls.ts` | keydown and keyup for flight, F, G, R, H, `, Esc, ?; drag, wheel, pinch, double click, pointer lock | `browser.ts`, and a table from action to deed |
| `ui/header-actions.ts` | Ctrl Z, Shift Ctrl Z, Shift C, Shift P, Esc | actions `undo`, `redo`, `link`, `shutter`, `back` |
| `ui/fields.ts`, `ui/panel.ts`, `ui/film-bag.ts`, `ui/history.ts` | Enter, Esc and arrows inside a field or list | ask `meaning(event)` |
| `ui/help.ts`, `index.html` | a list of keys written by hand | written from the bindings |
| `ui/benchmark.ts` | swallows all keys while it measures | stays: it is no action |
| `app/boot.ts` | pointer place for the octree view | stays: no key |

`photometric/renderer.ts` has no key handling any more. **Changed for the user:** redo is Ctrl Y (Shift Ctrl Z would need three keys), and saving a picture is P (Shift P still works).

## What others do

Read as search summaries and not in full, unless marked; third-party lists of game keys may be out of date.

| | Source | Taken from it |
|---|---|---|
| 1 | [W3C Gamepad drafts](https://www.w3.org/TR/2025/WD-gamepad-20250214/) | 17 buttons and 4 axes in the standard layout, an empty mapping otherwise; a pad shows only after a press: we say so, and teach unknown pads |
| 2 | [MDN, `KeyboardEvent.code`](https://developer.mozilla.org/docs/Web/API/KeyboardEvent/code) | Place on the board and not letter |
| 3 | [WICG Keyboard Map](https://wicg.github.io/keyboard-map) | Letters of the user's board, Chromium only; elsewhere we learn them as keys are pressed |
| 4 | [Unreal Enhanced Input](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine) | Actions, and contexts that say which bindings count |
| 5 | [Steam Input concepts](https://partner.steamgames.com/doc/features/steam_controller/concepts) | "Jump" and not "button A"; sets by situation; pictures asked for apart |
| 6 | [Kerbal Space Program keys](https://wiki.kerbalspaceprogram.com/wiki/Keys), [M in another list](https://defkey.com/kerbal-space-program-ksp-shortcuts) | M map; comma and period for time |
| 7 | [Xbox Accessibility Guideline 107](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/107) | Remap everything in the game; turning axes round for each stick; toggles for long holds; menus by single presses |
| 8 | [Game Accessibility Guidelines, remapping](https://gameaccessibilityguidelines.com/allow-controls-to-be-remapped-reconfigured) | The system's own remapping is only a safety net |
| 9 | [Doing Thumbstick Dead Zones Right](https://www.gamedeveloper.com/business/doing-thumbstick-dead-zones-right) | Round, rescaled dead zone |
| 10 | [Gaia Sky controls](https://gaia.ari.uni-heidelberg.de/gaiasky/docs/3.7.3/Controls.html) | Drag and wheel round a thing, W and S to thrust, power of the engine on the cross: our speed is there too |
| 11 | [Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/) | Whole steps, a rest, a limit for long frames |
| 12 | [Celestia keys](https://www.ibiblio.org/pub/Linux/docs/LDP/linuxfocus/common/src/article244/keybind.html) | G goes there, C centres, Esc stops a motion: so do ours |
| 13 | [Outer Wilds keys](https://www.magicgameworld.com/outer-wilds-keyboard-mouse-controls/) | One key each for map, autopilot and free look; look about without leaving the way |
| 14 | [No Man's Sky, controls](https://carlsguides.com/nomanssky/controls.php) | Both shoulders for the great engine: a chord for a rare, strong thing. Shift hurries |
| 15 | [Elite Dangerous, a player's wish to swap roll and yaw](https://steamcommunity.com/app/359320/discussions/0/592887157683670160) | People differ on roll and yaw: both can be changed, and the horizon is held |
| 16 | [Flight Simulator pad list](https://www.pcgamer.com/microsoft-flight-simulator-2020-controls-keyboard-controller), [its camera drone](https://forums.flightsimulator.com/t/how-to-using-the-drone-cam-tips-tricks/128165) | A held face button as a layer; sticks move and pan a free camera, zoom is layered |
| 17 | [Google Earth's flight page](https://developers.google.com/maps/documentation/earth/flight-simulator) | Map keys rest while flying: contexts again |

No page on SpaceEngine's own keys was found.

## Judged

Three fresh judges (language models, not people) saw only pictures of the page and guessed the seconds; nobody was timed.

| Round | Keys | Pad | Look | What tripped them |
|---|---|---|---|---|
| 1, two judges | about 8 s | about 15 s, over the ten | 7 and 7 of 10 | V like U; "any key finds it" unclear; "swap" where nothing came back; drawings of the pressed stick and the middle button; no buttons shown at the question |
| 2, one new judge | about 5 s with the search by key, 10 to 15 s by scrolling | 6 to 8 s, longer far down the list | 8 of 10 | the same two drawings still not read at once; the small arrow and the plus |

Since then the line at the bottom says in words what the chosen drawing means, and the heading stays in sight; that was not judged again. Pictures: branch `cloud/controls-images`.

## Weak

- With a pad and a list this long, an action far down takes more than ten seconds to reach. The keyboard has the search by key; the pad has nothing like it.
- **Not flown in the real renderer:** in the cloud browser its graphics timed out before the first picture. There only the menu was opened and closed by key. Flight was tried on the test page, with the same camera.
- **No real pad, trackpad or phone was used.** Pads in the tests are made up from what browsers are known to report; touch is Chromium's emulation.
- Triggers on pads without a standard layout, and crosses that report as one axis, follow the usual numbers and were not seen on a device.
- The one-handed sets leave rare actions to the list of all actions. Nobody with one hand has tried them.
- Turning time backwards, and skipping a journey, are agreed names here and not yet wired.
