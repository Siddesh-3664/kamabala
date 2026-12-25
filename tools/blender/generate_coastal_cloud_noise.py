"""Generate a seamless grayscale cloud noise texture using only Python stdlib."""
import math
import random
import struct
import sys
import zlib
from pathlib import Path

size = 512
random.seed(1831)
layers = []
for n, amplitude in ((4, .48), (8, .25), (16, .14), (32, .075), (64, .04), (128, .015)):
    layers.append((n, amplitude, [[random.random() for _ in range(n)] for _ in range(n)]))

def smooth(t):
    return t*t*(3-2*t)

def noise(x, y, n, grid):
    x, y = x*n/size, y*n/size
    ix, iy = int(x), int(y)
    u, v = smooth(x-ix), smooth(y-iy)
    a = grid[iy % n][ix % n]*(1-u) + grid[iy % n][(ix+1) % n]*u
    b = grid[(iy+1) % n][ix % n]*(1-u) + grid[(iy+1) % n][(ix+1) % n]*u
    return a*(1-v) + b*v

pixels = bytearray()
for y in range(size):
    pixels.append(0)
    for x in range(size):
        value = sum(a*noise(x, y, n, g) for n, a, g in layers)
        pixels.append(round(max(0, min(1, value))*255))

def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data) & 0xffffffff)

path = Path(sys.argv[1])
path.parent.mkdir(parents=True, exist_ok=True)
path.write_bytes(b"\x89PNG\r\n\x1a\n" +
    chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0)) +
    chunk(b"IDAT", zlib.compress(pixels, 9)) + chunk(b"IEND", b""))
