#!/bin/sh
# bands.sh: the kilnbacks in three bands, finished/bands-kilnback.png
cd "$(dirname "$0")"; S="size=1100,620"; for b in 0 1; do ./shot.sh casts/w30-kilnback.cast "kiln-$b" g=7 $S near=$b v.band=$b film.stops=1 > "out/kiln-$b.log" 2>&1; done
python3 heat.py out/kiln-0 near,b 28 5.5 out/kiln-2.png fins 2> /dev/null; python3 -c "
from PIL import Image
i=Image.open('out/kiln-1.png').convert('L').convert('RGB'); i.save('out/kiln-1.png')"
python3 tile.py out/kiln-all.png 1100 3 out/kiln-0.png out/kiln-1.png out/kiln-2.png; python3 label.py out/kiln-all.png finished/bands-kilnback.png "Kilnbacks in three bands: visible, near infrared 850 nm, thermal 10 micrometres at night, 28 C" "INVENTED. In the near infrared leaves and skins turn pale. By night the fins, fed with blood at 38.5 C, are the brightest things in the valley. The thermal view leaves out the wood."
