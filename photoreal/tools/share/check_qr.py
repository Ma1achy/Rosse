"""Reads our QR codes with an independent decoder (zxing-cpp, Apache 2.0; a test tool only, not shipped).
   pip install zxing-cpp numpy
   npx vite-node tools/share/qr-dump.ts > codes.json; python3 tools/share/check_qr.py codes.json"""
import collections, json, sys
import numpy as np, zxingcpp
codes = json.load(open(sys.argv[1])); bad = []; seen = collections.Counter()
for c in codes:
    n = c['size']; m = np.frombuffer(c['dark'].encode(), np.uint8).reshape(n, n) - 48
    img = np.pad(np.where(m, 0, 255).astype(np.uint8), 4, constant_values=255).repeat(4, 0).repeat(4, 1)
    got = zxingcpp.read_barcodes(img, formats=zxingcpp.BarcodeFormat.QRCode)
    ok = len(got) == 1 and got[0].text == c['text'] and got[0].ec_level == c['level']
    seen[(c['version'], c['level'])] += 1
    if not ok: bad.append((c['version'], c['level'], got[0].text[:40] if got else None))
print(len(codes), 'codes,', len(seen), 'pairs of version and level,', len(bad), 'not read back', bad[:10])
sys.exit(bool(bad))
