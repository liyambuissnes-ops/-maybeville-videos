"""Move the MP4 'moov' index in front of 'mdat' so phones / in-app players can stream it (like ffmpeg -movflags faststart).
Pure Python. Use: faststart(path)  or  python faststart.py file.mp4 ..."""
import struct, sys

def _atoms(b, s, e):
    while s + 8 <= e:
        n, t = struct.unpack('>I4s', b[s:s + 8]); h = 8
        if n == 1: n = struct.unpack('>Q', b[s + 8:s + 16])[0]; h = 16
        elif n == 0: n = e - s
        yield t, s, h, n; s += n

def _patch(b, s, e, d):
    for t, p, h, n in _atoms(b, s, e):
        if t in (b'moov', b'trak', b'mdia', b'minf', b'stbl', b'edts'):
            _patch(b, p + h, p + n, d)
        elif t in (b'stco', b'co64'):
            cnt = struct.unpack('>I', b[p + h + 4:p + h + 8])[0]; q = p + h + 8
            w, f = (4, '>I') if t == b'stco' else (8, '>Q')
            for i in range(cnt):
                o = q + i * w; b[o:o + w] = struct.pack(f, struct.unpack(f, b[o:o + w])[0] + d)

def faststart(path):
    b = bytearray(open(path, 'rb').read()); top = list(_atoms(b, 0, len(b)))
    names = [t for t, *_ in top]
    if b'moov' not in names or b'mdat' not in names or names.index(b'moov') < names.index(b'mdat'):
        return False
    mv = next(a for a in top if a[0] == b'moov'); moov = bytearray(b[mv[1]:mv[1] + mv[3]])
    _patch(moov, 0, len(moov), len(moov))
    out = bytearray()
    for t, s, h, n in top:
        if t == b'moov': continue
        if t == b'mdat' and moov: out += moov; moov = None
        out += b[s:s + n]
    open(path, 'wb').write(out); return True

if __name__ == '__main__':
    for p in sys.argv[1:]: print(p, 'FASTSTART' if faststart(p) else 'already ok')
