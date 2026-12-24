"""Grain out of a picture before the film step, by ../planet-rivers/still.py, whose thresholds are made for daylight: the picture is brought to daylight's level first and put back. python3 calm.py in.raw"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'planet-rivers')); from still import still
b = open(sys.argv[1], 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); im = np.frombuffer(b[44:], '<f4').reshape(h, w, 4); k = 1. / max(float(np.median(im[..., 1])), 1e-12); o = still((im * k).astype(np.float32), 5, float(os.environ.get('CALM', .40))) / k; open(sys.argv[1], 'wb').write(b[:44] + o.astype('<f4').tobytes())
