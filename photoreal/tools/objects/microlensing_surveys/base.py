"""Puts the microlensing reference code on the path. Everything here builds on it and changes none of it."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LENS = os.path.join(os.path.dirname(HERE), 'microlensing')
for p in (HERE, LENS):
    if p not in sys.path: sys.path.insert(0, p)
