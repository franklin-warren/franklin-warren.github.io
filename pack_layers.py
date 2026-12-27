"""Pack slice.py's layers.json into layers-packed.json, the smaller file the site loads.
Coordinates become quarter-millimetre integers stored as zigzag varint deltas, then base64.
Usage: python3 pack_layers.py layers.json layers-packed.json"""
import base64, json, struct, sys

src, dst = (sys.argv[1:3] + ['layers.json', 'layers-packed.json'][len(sys.argv) - 1:])[:2]
d = json.load(open(src))
out = bytearray(b'HXL1') + struct.pack('<4f', *d['size'], d['step'])
def uv(n):
    while n >= 0x80:
        out.append((n & 0x7f) | 0x80); n >>= 7
    out.append(n)
zz = lambda v: (v << 1) ^ (v >> 31)
uv(len(d['layers']))
for L in d['layers']:
    for k in 'owf':
        uv(len(L[k]))
        for r in L[k]:
            q = [round(v * 4) for v in r]; uv(len(q) // 2)
            px = py = 0
            for i in range(0, len(q), 2):
                uv(zz(q[i] - px)); uv(zz(q[i + 1] - py)); px, py = q[i], q[i + 1]
json.dump({'format': 'HXL1 varint deltas, 0.25 mm units', 'data': base64.b64encode(out).decode()}, open(dst, 'w'))
print(dst, len(out), 'bytes before base64')
