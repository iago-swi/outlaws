# Lone Hand — Blender trial

**Version 0.5.1** · [What changed (changelog)](CHANGELOG.md) · built from [Lone Hand 2.7.0](../Claude/)

A trial: what does *Lone Hand* look like when its people, its buildings, its weapons, its trees, its animals and its far country come from
[Blender](https://www.blender.org/) instead of being put together from coloured shapes by the game's own code?
Three of the nine chapters are done this way, and only these three can be played here: **Dry Gulch**, **Kagemori**
and **Uri**. The other six are greyed out on the title screen; play them in [Lone Hand](../Claude/). The game
itself (rules, enemies, maps, online play) is that of Lone Hand 2.7.0.

**[Play it in your browser](https://iago-swi.github.io/outlaws/Claude-Blender/)**

The game of record is still [Lone Hand](../Claude/). Nothing in its folder was changed for this trial.

![Before and after in the three chapters: the street, the saloon, the church and the corral of Dry Gulch; the tea house, a farmhouse and the shrine of Kagemori; a chalet, a barn and the keep of Uri; and rows of figures, each as the game builds it and as it comes from Blender](comparison.jpg)

![The landmarks before and after: the train of Dry Gulch, its church and the headframe of the mine; the shrine, the pagoda and the castle of Kagemori; the keep and the mill of Uri](landmarks.jpg)

![Before and after: the revolver, the crossbow and the katana in the hand; horses, a cow, a cherry tree; the castle of Kagemori and the keep of Uri](arms-and-nature.jpg)

![Version 0.4.0 and version 0.5.0: the mesas of Dry Gulch, the bamboo and the pond of Kagemori in the mist, the campfire, the meadow and the shore of Uri](air-and-far.jpg)

## What comes from Blender

| | Dry Gulch | Kagemori | Uri |
| --- | --- | --- | --- |
| People, **modelled** | all 12 looks: outlaws, the boss, the three heroes, the three duel villains, townspeople, the priest | all 14 looks: ninja, rōnin, archers, the Iron Rōnin, heroes, villains, villagers, komusō, geisha | all 13 looks: Habsburg soldiers, knights, the bailiff, heroes, villains, villagers, the monk |
| Houses, **modelled** | the 12 houses of Main Street, inside and out | the 6 houses built on one plan: tea house, farmhouses, dōjō, hermitage | the 2 chalets and the 4 barns on staddle stones |
| Landmarks, **modelled** | the train, the headframe and the ore cart of the mine, the wheel of the windmill | the castle: base, wall and keep of three storeys | the keep above the masons' store, with its merlons |
| Everything else that stands, **reworked** | 1 686 shapes: church, station, barn, corral, water tower, windmill, mine, fences, bridge, furniture | 726 shapes: shrine, pagoda, gates, bridges, lanterns, furniture | 1 055 shapes: chapel, the keep's ground floor, mill, camp, palisade, landing, tower, fences, furniture |
| Weapons and hands, **modelled** | revolver, carbine, sabre | katana, long bow and arrow | crossbow and bolt, halberd, sword |
| Plants and rocks, **modelled** | saguaro, sagebrush, boulders | cherry, maple and pine, bushes, boulders | fir, boulders |
| Animals, **modelled** | horses, a mule, hens | the ox | cows, a goat, mules |
| Far off, **modelled** | the eleven mesas round the town; the one the railway runs into has its tunnel | the sixteen hills, the great mountain | (the mountains are the ground itself: their rock and snow are painted anew) |
| Underfoot, **modelled** | grass | bamboo near the paths, grass, ferns, reeds | grass, flowers, reeds |

Two ways of using Blender, and the difference shows:

- **Modelled.** The people and the houses of one plan were designed anew in Blender scripts. Every figure is
  dressed from one library of parts on one skeleton: a body, a face, hair, 11 kinds of hat and helmet, 15 beards
  and hairstyles, 25 garments. The game picks the parts a look wears and colours them, as it does with its own
  shapes, so the random variety of the characters is kept; and the skeleton's joints sit exactly where the game's
  figures have theirs, so the game's own animation code moves them. The houses stand on the plans of the game's
  houses: clapboards, cornices, verandas, squared logs, curved roofs.
- **Reworked.** Everything else is still laid out by the game's own code, shape by shape; with `?dump` the game
  writes these shapes down, and Blender gives each one a better version by rule: a wooden wall, floor, door or
  table top becomes boards in relief, each a shade of its own; posts, beams and blocks have their edges planed
  off; cylinders get more sides; roofs get a thickness, boards underneath and barge boards; then shade is baked
  over the whole place, with dirt where things meet the ground. It is a finish, not a new design: the church is
  the same church, better made.

- **Landmarks, redrawn.** Ten places stand out and got more than the general rework: in Dry Gulch the church, the
  railroad (the station and the train), the water tower and the mine; in Kagemori the shrine, the pagoda and the
  castle; in Uri the chapel, the keep and the mill.
  - *The castle of Kagemori and the keep of Uri* are models of their own since 0.4.0 (`landmark.py`), because dressing
    their walls changed little: they were stacked blocks. The castle stands on a base of great stones that leans in,
    steeper towards the top, with long stones laid crosswise up its corners; its keep has white plaster over black
    boards, barred windows, rafters under each curved roof, a gable front and back and the gilded fish on the ridge.
    The keep of Uri, above the masons' store, is laid in courses of ashlar with long and short stones up the corners,
    arrow loops and the holes of the scaffold; one of its merlons is still to be built. Both stand on the game's own
    plan and keep its colliders.
  - *The train* is modelled anew (`extras.py`): an engine with a banded boiler, a flared stack, domes, a bell, a
    headlamp, spoked wheels and a slatted cow-catcher; a tender heaped with coal; a boarded boxcar; a coach with lit
    windows. The game moves it as before.
  - *The mine* has something it never had: a headframe with its sheave wheel on the outcrop, and an ore cart on
    the rails.
  - *The water tower's tank* is a vat of staves bound with iron hoops.
  - *The buildings* are read back out of the game's shapes (`dress.py`): which wall pieces lie in one plane, where
    the plane has its doors and windows, which side is outside. Then each wall gets what the boxes never had, in
    the manner of the place: surrounds to doors and windows (pointed hoods on the wooden church, stone lintels and
    sills in Uri, dark frames in Kagemori), a plinth, a cornice, corner boards or quoins, a timber frame on
    plaster, rafters under every curved roof. The gain is plain on the church, the pagoda, the shrine and the mill.
- **Weapons and hands** (`arms.py`). Each is modelled in the very space the game builds its own in, part by part: the
  hand that grips a handle, the forearm (a sleeve with folds and a cuff, in the hero's colours), the revolver with
  its drum and its hammer as parts of their own, the bow and its arrow, the crossbow and its bolt. The game swaps
  its shapes for these and moves them as before: the drum still turns, the string is still drawn. The figures carry
  the same models, turned into the space of the right arm.
- **Plants, rocks and animals** (`nature.py`). The game draws one saguaro, one fir, one boulder many times over, and
  each animal is a shape of its own that breathes, runs and falls: only the shape is replaced. Colours the game
  chooses (a horse's coat and mane, a cow's two colours, the leaves of a cherry or a maple) stay the game's: the
  model is white there. Where a tree, a rock or an animal can be bumped into is still decided on the game's own
  shape, so nothing stands in the way that did not before.

- **Far off and underfoot** (`far.py`). A mesa, a hill, the great mountain are each made once, for a radius and a height of
  one, and stretched by the game to the size it gave its own. A culm of bamboo, a tuft of grass, a fern, a clump of reeds are
  a few dozen triangles each, because the game draws them by the thousand; grass, reeds and ferns carry no colour of their
  own, only how far up the blade a point is, and the game colours them from root to tip in the chapter's greens.
  One mesa is made in its place and at its size: the railway of Dry Gulch runs into it (in Lone Hand the train simply comes
  out of the rock), so Blender cuts a tunnel through its skirt and into the cliff, where the track goes.

## What is new in the picture without Blender

Since 0.5.0 the trial also changes how the game itself draws, in `src/gfx.js` and `src/fx.js`; this is not Blender's doing,
and `?classic` shows it too.

- **The air.** The haze of every surface takes the colour of the sun where one looks towards it, and a mist lies on the low
  ground and thins out upward (each chapter says how much). It is worked out at the corners of each shape, not at each
  point of the picture, which is why it costs next to nothing.
- **Cloud shadows** drift over the land in Dry Gulch and Uri, with the wind that moves the clouds.
- **Fires**: a flame drawn by a small program on three crossed sheets, embers, smoke; lamps and fires flicker; chimneys
  smoke; in Dry Gulch gusts of dust run along the ground.

In both cases the game keeps its own colliders: you enter the same doors, climb the same ladders and stand on the
same roofs. The reworked wooden walls can still be shot through and broken, as in Lone Hand.

## What does not

- The ground itself, the butte one climbs in Dry Gulch, cliffs, water, the sky.
- The leaves of the bamboo, and the bamboo that stands away from the paths.
- The throwing stars, the blowgun, what is thrown from the bag (dynamite, stones) and what heals: the hand that holds
  them is Blender's, the thing is the game's. Glass, cloth, paper screens, lamps.
- An animal that turns on you becomes an enemy, and that enemy is the game's own figure.
- Small things that break at a touch (bottles, cups, tools) and what the levels made breakable themselves
  (crates, barrels, tables): they are the game's, and break as before.
- The walls of the *modelled* houses (Main Street, the chalets, the barns) cannot be shot through or broken:
  each house is one model.
- The mission of Dry Gulch is not in this version at all: a second church beside the first, it was taken out of the chapter here. It stands as ever in Lone Hand.
- Chapters IV to IX.
- The models were made by scripts, not by a sculptor's hand: they are tidier and richer than the shapes they
  replace, not the work of a 3D artist.

## Compare for yourself

Add these to the address of the game:

- `?classic` shows the same game without anything from Blender.
- `?level=1&pair` (or `2`, `3`) starts the chapter with all its looks in a row in front of you, each figure twice:
  as the game builds it (left) and from the Blender parts (right).

## Figures

Measured on the laptop named in Lone Hand's README (Intel Arc 140V), 1920 × 1080, high graphics, 30 enemies,
from the place where the chapter starts; three runs of four seconds each. Read the two columns against each
other, not against Lone Hand's own table.

| | Dry Gulch | Kagemori | Uri |
| --- | --- | --- | --- |
| Frames per second, Blender | 81 | 55 | 66 |
| Frames per second, classic | 92 | 60 | 70 |
| Triangles drawn, Blender | 2.49 million | 2.24 million | 3.76 million |
| Triangles drawn, classic | 0.95 million | 0.67 million | 2.01 million |
| Draw calls, Blender | 430 | 310 | 430 |
| Draw calls, classic | 800 | 600 | 850 |

These are measured in a Chrome without a window, three times each, turn and turn about with the version before; the
middle one is given. Version 0.4.0 measured in the same minutes gave 77, 55, 66. The machine was warm
and the numbers move by several frames from one run to the next: read them against each other.

| Model file | Contents | Size in the page |
| --- | --- | --- |
| `people.lhm` | 61 parts, 23 364 vertices, 35 848 triangles | 259 KB |
| `west.lhm` | 12 houses, the train, the headframe, the ore cart, the windmill's wheel: 164 344 vertices, 186 656 triangles | 1 682 KB |
| `japan.lhm` | 6 houses and the castle, 67 732 vertices, 78 138 triangles | 693 KB |
| `swiss.lhm` | 2 chalets, a barn and the keep, 34 788 vertices, 39 318 triangles | 351 KB |
| `west-scenery.lhm` | 1 686 shapes, 122 594 vertices, 102 232 triangles | 820 KB |
| `japan-scenery.lhm` | 726 shapes, 83 242 vertices, 83 472 triangles | 752 KB |
| `swiss-scenery.lhm` | 1 055 shapes, 75 437 vertices, 65 774 triangles | 622 KB |
| `arms.lhm` | the hand, the forearm, 8 weapons in the hand and 7 as the figures carry them: 23 067 vertices, 27 688 triangles | 214 KB |
| `nature.lhm` | 9 rocks, 2 bushes, saguaro, fir, 3 broadleaf trees, 5 animals: 13 785 vertices, 21 099 triangles | 180 KB |
| `far.lhm` | 3 mesas and the one with the tunnel, 3 hills, the great mountain, a bamboo culm, grass, reeds, a fern, a flower: 13 411 vertices, 15 745 triangles | 147 KB |

The game is still one file, `index.html`: 9.8 MB instead of 2.2 MB (6.4 MB instead of 0.9 MB when a web server
compresses it). Reading the models takes about half a second when the game starts.

## Run it

Play online with the link above, or download this folder and open `index.html` in a current version of Chrome or
Edge (`Play.bat` on Windows). No installation and no internet connection are needed, except for games online.
How to play: see [Lone Hand's README](../Claude/README.md).

## Technical notes

- **Scripts, not files drawn by hand.** `source/blender/` holds the Python scripts that Blender 5.3 runs without
  its window: `people.py` (the library of parts), `town.py` (Main Street, from the options of the game's `bld()`,
  kept in `west.json`), `village.py` (the Japanese houses, the chalets, the barn), `extras.py` (the train, the headframe,
  the ore cart), `landmark.py` (the castle, the keep, the windmill's wheel), `arms.py` (hands and weapons), `nature.py`
  (plants, rocks, animals), `far.py` (mesas, hills, the great mountain; bamboo, grass, reeds, ferns), `refine.py` (the rework of everything else, from `dump/<chapter>.json`), `dress.py` (the
  landmarks' walls and roofs), `lib.py` (lofts, lathes, the mesh), `pack.py` (shading and the model file). Blender bevels the woodwork and weights the normals; the scripts bake ambient occlusion into the
  vertices with Blender's ray casting.
- **The model file** (`.lhm`, see `pack.py`): positions as 16-bit numbers, normals and colours as bytes, deflated;
  about a tenth of the size of the same model as glTF. `source/src/blend.js` reads it with the browser's own
  `DecompressionStream`; no loader library is added to the game.
- **Modelled things in the game**: `makeHumanoid()` hands over to `blendHumanoid()` in the three chapters; a house
  is placed with `blendPlace()` and the game's own builder for it becomes a "ghost" that makes colliders only
  (`Builder.ghost`).
- **Reworked things in the game**: while a chapter is built, the builder sets the shapes of standing things aside
  (`Builder.capture`). Each shape has a signature (its material, its size and its place, to the centimetre); the
  model file holds the Blender version of every shape under the same signature, as a range of triangles of its
  own. A shape whose signature is found is replaced; one that is not goes into the scenery as it is, so nothing
  can go missing. A wall the game can break keeps its piece and is given the range of its Blender triangles.
- **Weapons, plants, rocks, animals in the game**: `blendGeo()` hands the game a model as a plain shape of its own, tinted
  where the model names a colour (`flat@coat`, `flat@sleeve`); the game then treats it as it treats its own shapes
  (merged into a weapon, drawn many times over as a tree, given to an animal).
- **To the game they are scenery like any other**: plain triangles in the game's own materials, so shots, lines of
  sight and standing on roofs work on them as before.
- **Build**: in `source/`, `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --python blender/build.py`
  writes `src/models/*.lhm`; then `npm ci` and `npx vite build` write `dist/index.html`. After a change to what a
  chapter builds, open the built game with `?level=1&dump` (2, 3): `game.blend.dump` then holds the shapes to save
  as `blender/dump/<chapter>.json`, and the scenery files are built again from them.
- **Licences**: as Lone Hand (`licenses/`). Blender is used as a tool; what it produces here is part of this project.
