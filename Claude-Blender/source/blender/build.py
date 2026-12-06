# Builds the models of the Blender version and writes them, as .lhm files (see pack.py), into src/models/.
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --python blender/build.py -- [people west]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'src', 'models')
os.makedirs(OUT, exist_ok=True)
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
from lib import reset
from pack import export_building

if not want or 'people' in want:
    import people
    people.build(os.path.join(OUT, 'people.lhm'))
if not want or 'west' in want:
    import town
    reset()
    import extras
    import landmark
    export_building(os.path.join(OUT, 'west.lhm'), town.build() + extras.build() + landmark.build_fan())      # Main Street; the train, the headframe and the ore cart; the windmill's wheel
if not want or 'japan' in want:
    import village
    reset()
    import landmark
    export_building(os.path.join(OUT, 'japan.lhm'), village.build_japan() + landmark.build_castle())           # the six houses; the castle
if not want or 'swiss' in want:
    import village
    reset()
    import landmark
    export_building(os.path.join(OUT, 'swiss.lhm'), village.build_swiss() + landmark.build_keep())             # chalets and barn; the upper part of the keep
if not want or 'arms' in want:
    import arms
    reset()
    import arms2
    export_building(os.path.join(OUT, 'arms.lhm'), arms.build() + arms2.build())               # the hands and the weapons (arms2: those of chapters IV to IX)
if not want or 'nature' in want:
    import nature
    reset()
    export_building(os.path.join(OUT, 'nature.lhm'), nature.build())                           # plants, rocks, animals
if not want or 'beasts' in want:
    import beasts
    reset()
    export_building(os.path.join(OUT, 'beasts.lhm'), beasts.build())                           # the animals that fight and the horseman's horse, each in three pieces
if not want or 'far' in want:
    import far
    reset()
    export_building(os.path.join(OUT, 'far.lhm'), far.build())                                 # mesas, hills, the great mountain; bamboo, grass, reeds, ferns, a flower
for ch in ('greece', 'north', 'war', 'russia', 'tibet', 'aztec'):       # the monument of each later chapter, a model of its own (monument_<chapter>.py): the temple of Athena, the jarl's hall, the church of Sainte-Aubine, St Nicholas, the monastery of Che La, the Great Temple
    if (not want or ch in want) and os.path.exists(os.path.join(HERE, 'monument_' + ch + '.py')):
        mod = __import__('monument_' + ch)
        reset()
        export_building(os.path.join(OUT, ch + '.lhm'), mod.build())
for ch in ('west', 'japan', 'swiss', 'greece', 'north', 'war', 'russia', 'tibet', 'aztec'):
    if not want or 'scenery' in want or (ch + '-scenery') in want:
        import refine
        refine.build(ch, os.path.join(OUT, ch + '-scenery.lhm'))
