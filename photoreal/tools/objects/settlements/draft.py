"""Quick look at rasters while building: python3 draft.py IN.raw W H OUT.png (RGB bytes, first row south)."""
import sys, numpy as np
from PIL import Image
a = np.fromfile(sys.argv[1], np.uint8).reshape(int(sys.argv[3]), int(sys.argv[2]), 3); Image.fromarray(a[::-1]).save(sys.argv[4])
