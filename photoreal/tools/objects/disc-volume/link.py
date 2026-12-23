"""Puts the sibling reference folders on the import path. compact-objects/disc.py and lensing-system/path.py keep their names."""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__))
for _n in ('compact-objects', 'disc-elements', 'lensing-system'):
    _p = os.path.join(_H, '..', _n)
    if _p not in sys.path: sys.path.insert(0, _p)
if _H not in sys.path: sys.path.insert(0, _H)
