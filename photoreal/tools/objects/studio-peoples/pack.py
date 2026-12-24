"""Keeps record files readable: short lists and objects on one line. python3 pack.py files..."""
import json, sys, re
def put(x, d=0):
    s = json.dumps(x, ensure_ascii=False)
    if len(s) + d < 170 or not isinstance(x, (dict, list)): return s
    p = '\n' + ' ' * (d + 1)
    if isinstance(x, dict): return '{' + ','.join(p + json.dumps(k, ensure_ascii=False) + ': ' + put(v, d + 1) for k, v in x.items()) + '\n' + ' ' * d + '}'
    return '[' + ','.join(p + put(v, d + 1) for v in x) + '\n' + ' ' * d + ']'
if __name__ == '__main__':
    for f in sys.argv[1:]: x = json.load(open(f)); open(f, 'w').write(put(x) + '\n')
