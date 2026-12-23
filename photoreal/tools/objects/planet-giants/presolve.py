"""Solve one planet's flow and store it: python3 presolve.py jupiter"""
import sys, flow, presets_flow as P
for k in sys.argv[1:]: flow.run(getattr(P, k)())
